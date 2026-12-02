;; SPDX-License-Identifier: CC-BY-NC-SA-4.0
;; Copyright © 2026 Vaelii LLC and the Vaelii contributors.
(ns vaelii.edu.session
  "Reads the fenced blocks of the pages under `textbook/` and `courses/`, and runs a
  ```clojure run block as a session, each in KBs of its own, checking every `;=>` result.
  The rules are the engine's (`test/vaelii/doc_examples_test.clj`). The word `run` in the
  fence opts a block in. A `;=>` comment holding one EDN form is compared with `=`, and a
  prose one is left alone. Every `:space` a block names is rewritten to one of its own,
  and `v` and `starter` are aliased.

  A block that opens the shipped KB as `(starter/load-into (v/open-kb {}))` gets an
  ephemeral fork (`v/fork`) of one starter KB, loaded once per run. The runner rewrites
  that form before it evaluates it, so the page holds what a reader pastes. Any other
  call of `starter/load-into` loads the starter in place. A failure names the file line
  of the form that failed."
  (:require [clojure.edn :as edn]
            [clojure.java.io :as io]
            [clojure.string :as str]
            [clojure.walk :as walk]
            [vaelii.core :as v]
            [vaelii.starter :as starter])
  (:import (clojure.lang LineNumberingPushbackReader)
           (java.io File PushbackReader StringReader)))

;; ---- the pages, and the blocks in them ----------------------------------

(def text-dirs ["textbook" "courses"])

(defn md-files
  "Every .md file under the directories `dirs`, sorted by path. Paths are relative to
  the project root, which is the runner's working directory."
  [dirs]
  (->> dirs
       (mapcat #(file-seq (io/file %)))
       (filter #(and (.isFile ^File %) (str/ends-with? (.getName ^File %) ".md")))
       (sort-by #(.getPath ^File %))))

(defn fenced-blocks
  "Every fenced block in `text` as `{:file :line :end :info :body}`, `:line` being the
  opening fence's line and `:end` the closing one's. The body loses the opening fence's
  indentation. The closing fence is a bare ```."
  [file text]
  (loop [lines (map-indexed (fn [i l] [(inc i) l]) (str/split-lines text))
         open  nil
         buf   []
         out   []]
    (if-let [[n line] (first lines)]
      (cond
        (and (nil? open) (str/starts-with? (str/triml line) "```"))
        (let [indent (- (count line) (count (str/triml line)))]
          (recur (rest lines) {:file file :line n :indent indent
                               :info (str/trim (subs (str/triml line) 3))} [] out))

        (and open (= "```" (str/trim line)))
        (recur (rest lines) nil [] (conj out (-> open
                                                 (assoc :body (str/join "\n" buf) :end n)
                                                 (dissoc :indent))))

        open  (recur (rest lines) open
                     (conj buf (let [k (min (:indent open)
                                            (- (count line) (count (str/triml line))))]
                                 (subs line k)))
                     out)
        :else (recur (rest lines) open buf out))
      out)))

(defn clojure-blocks
  "Every fenced block whose info string names `clojure`, across the pages under `dirs`."
  [dirs]
  (for [^File f (md-files dirs)
        blk     (fenced-blocks (.getPath f) (slurp f))
        :when   (= "clojure" (first (str/split (:info blk) #"\s+")))]
    blk))

(def known-markers
  "The info-string words a clojure fence may carry after the language: `run` for this
  runner, and `composed` for `scripts/check-examples.py`."
  #{"run" "composed"})

(defn markers [blk]
  (set (rest (str/split (:info blk) #"\s+"))))

(defn marked? [blk] (contains? (markers blk) "run"))

;; ---- reading a block into forms, with the comment that follows each ------

(defn- comment-after
  "Consumes whitespace and whole-line comments up to the next form, and returns the
  comment text with each leading `;` dropped and the lines joined. A `;=>` comment on
  the line the form ends on and one on the line under it read the same."
  [^PushbackReader r]
  (loop [acc []]
    (let [c (.read r)]
      (cond
        (neg? c) (str/join " " acc)
        (Character/isWhitespace (char c)) (recur acc)
        (= \; (char c))
        (let [sb (StringBuilder.)]
          (loop []
            (let [d (.read r)]
              (when (and (not (neg? d)) (not= \newline (char d)))
                (.append sb (char d))
                (recur))))
          (recur (conj acc (str sb))))
        :else (do (.unread r c) (str/join " " acc))))))

(defn- has-ellipsis?
  "Is `x` a sketch, with an elision anywhere in it?"
  [x]
  (boolean (some #(and (symbol? %) (contains? #{"…" "..."} (name %)))
                 (tree-seq coll? seq x))))

(defn- expectation
  "The value a `;=>` comment claims, as `{:value v}`, or nil when the comment is prose or
  a sketch. One EDN form is read after the arrow. The form is the claim when nothing
  follows it, or a parenthetical, a dash or a further comment does."
  [text]
  (when-let [after (second (re-find #"^[;\s]*=>\s*(.*)$" (or text "")))]
    (let [r (PushbackReader. (StringReader. after))
          v (try (edn/read {:eof ::eof} r) (catch Exception _ ::unreadable))]
      (when-not (contains? #{::eof ::unreadable} v)
        (let [remainder (str/trim (slurp r))]
          (when (and (not (has-ellipsis? v))
                     (or (str/blank? remainder)
                         (some #(str/starts-with? remainder %) ["(" "—" "--" ";"])))
            {:value v}))))))

;; ---- the shipped KB, loaded once ------------------------------------------

(def ^:private real-open-kb v/open-kb)

(def ^:private starter-base
  "The one KB the starter is loaded into per run. No block receives it, so no block
  writes to it."
  (delay (starter/load-into (real-open-kb {:space [::starter-base]}))))

(def ^:private ^:dynamic *opened*
  "The KBs the running block opened, closed when it ends."
  nil)

(defn- starter-fork
  "An ephemeral fork of the starter KB, which `run-block` closes when the block ends."
  []
  (let [kb (v/fork @starter-base)]
    (swap! *opened* conj kb)
    kb))

(defn- resolves-to? [ns x the-var]
  (and (symbol? x)
       (= the-var (try (ns-resolve ns x) (catch Exception _ nil)))))

(defn- starter-idiom?
  "Is `x` the form `(starter/load-into (v/open-kb {}))`, or the same with no options
  map, under whatever aliases namespace `ns` gives the two vars?"
  [ns x]
  (and (seq? x) (= 2 (count x))
       (resolves-to? ns (first x) #'starter/load-into)
       (let [arg (second x)]
         (and (seq? arg)
              (resolves-to? ns (first arg) #'v/open-kb)
              (or (= 1 (count arg)) (= [{}] (rest arg)))))))

(defn- share-the-starter
  "Rewrites each starter idiom in `form` to a call of `starter-fork`."
  [ns form]
  (walk/prewalk #(if (starter-idiom? ns %)
                   (list (list 'var `starter-fork))
                   %)
                form))

;; ---- running one block ---------------------------------------------------

(def ^:private space-counter (atom 0))

(defn describe [^Throwable t]
  (str (.getSimpleName (class t)) ": " (.getMessage t)))

(defn run-block
  "Evaluates block `blk` form by form in a scratch namespace, on stores of its own.
  Returns one `{:line :message}` per failure: a `;=>` result that differs, and the form
  that threw, which ends the block. `:line` is the line in the page.

  `after`, when given, is called with the scratch namespace once every form has run
  with no failure, before the block's KBs close, and returns further failures."
  ([blk] (run-block blk nil))
  ([{:keys [line body]} after]
   (let [spaces   (atom {})
         space    (fn [named]
                    (get (swap! spaces update named
                                #(or % [::session (swap! space-counter inc)]))
                         named))
         nsym     (gensym "vaelii.edu.session")
         r        (LineNumberingPushbackReader. (StringReader. body))
         failures (atom [])
         at       #(+ line %)]
     (create-ns nsym)
     (binding [*opened* (atom [])]
       (try
         (with-redefs [v/open-kb (fn
                                   ([] (v/open-kb {}))
                                   ([opts]
                                    (let [kb (real-open-kb
                                              (assoc opts :space (space (:space opts ::unnamed))))]
                                      (swap! *opened* conj kb)
                                      kb)))]
           (binding [*ns* (the-ns nsym)
                     *read-eval* false]
             (refer 'clojure.core)
             (alias 'v 'vaelii.core)
             (alias 'starter 'vaelii.starter)
             (comment-after r)
             (loop []
               (let [n    (.getLineNumber r)
                     form (try (read {:eof ::eof} r)
                               (catch Exception e
                                 (swap! failures conj {:line (at n) :message
                                                       (str "the block does not read: " (describe e))})
                                 ::eof))]
                 (when-not (= ::eof form)
                   (let [want  (expectation (comment-after r))
                         value (try {:value (eval (share-the-starter *ns* form))}
                                    (catch Throwable t
                                      (swap! failures conj {:line (at n) :message
                                                            (str "the form throws: " (describe t))})
                                      nil))]
                     (when value
                       (when want
                         (let [same (try (= (:value want) (:value value))
                                         (catch Throwable t t))]
                           (when-not (true? same)
                             (swap! failures conj
                                    {:line (at n) :message
                                     (if (instance? Throwable same)
                                       (str "the result throws when compared: " (describe same))
                                       (str "`;=>` says " (pr-str (:value want))
                                            ", the form returns " (pr-str (:value value))))}))))
                       (recur))))))
             (when (and after (empty? @failures))
               (swap! failures into (after (the-ns nsym))))))
         (finally
           (doseq [kb @*opened*]
             (try (v/clear! kb) (v/close! kb) (catch Throwable _ nil)))
           (remove-ns nsym))))
     @failures)))

(def page-filter
  "The comma-separated path substrings `EDU_SESSIONS` names, or nil when it is unset. A
  set filter runs only the `run` blocks of a page whose path contains one of them."
  (some->> (System/getenv "EDU_SESSIONS") (re-seq #"[^,\s]+") seq))

(defn selected? [blk]
  (or (nil? page-filter) (some #(str/includes? (:file blk) %) page-filter)))

(defn failures-in
  "Every failure of every `run` block of the pages under `dirs` that `select?` accepts
  (every block, by default), as `file:line — message`. `after-for` maps a block to the
  `after` fn `run-block` calls for it, or to nil."
  ([dirs] (failures-in dirs (constantly true) (constantly nil)))
  ([dirs select? after-for]
   (for [blk     (filter #(and (marked? %) (select? %)) (clojure-blocks dirs))
         failure (run-block blk (after-for blk))]
     (str (:file blk) ":" (:line failure) " — " (:message failure)))))
