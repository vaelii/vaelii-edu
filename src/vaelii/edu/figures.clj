;; SPDX-License-Identifier: CC-BY-NC-SA-4.0
;; Copyright © 2026 Vaelii LLC and the Vaelii contributors.
(ns vaelii.edu.figures
  "Draws the figures of the pages under `textbook/` and `courses/`. A figure is an HTML
  comment holding an EDN map, then an SVG image line:

      <!-- figure {:term dog :ctx CxPets} -->
      ![Caption sentence.](figures/name.svg)

  The figure is the first graph a page of the KB browser draws, read from context `:ctx`
  (the browser's default when absent), or for `:page :network` a graph this namespace
  draws from `qualitative-network`. `:page` names the page: `:term` (the default) is
  the term page's concept graph of `:term`, `:closure` the drawing of every supertype of
  `:term` (`:dir` `genls`, the default) or every subtype (`specs`), `:why` the proof of
  `:sentence` as stored in `:ctx`, `:network` the constraint network calculus `:calc`
  computes over `:ctx` (`:draw timeline` its timeline instead of its graph), `:vantage` the
  sentence or term `:q` as `:ctx` and the contexts around it read it, and `:signs` the sign
  network over `:ctx`, a context name or a ground context application. The KB is
  the one in the var `kb` (or the var `:kb` names) of the nearest `clojure run` block
  above the comment, as that session left it.
  Every page but `:network` draws through `vaelii.web/handler`. `:network` reads
  `qualitative-network` and lays the graph out with `vaelii.browser.svg`, since the
  browser has no constraint-network page. The file holds the graph's SVG with the term
  colours in a `<style>` of its own and the caption as its label.

  `lein test` fails a figure whose file differs from the drawing. `lein figures` writes
  every figure file; `lein figures <substring>…` writes the figures of the pages whose
  path contains one."
  (:require [clojure.edn :as edn]
            [clojure.java.io :as io]
            [clojure.string :as str]
            [hiccup2.core :as h]
            [vaelii.browser.svg :as svg]
            [vaelii.core :as v]
            [vaelii.edu.session :as session]
            [vaelii.web :as web])
  (:import (java.net URLEncoder)))

;; ---- the figures on a page ------------------------------------------------

(def ^:private figure-comment #"^\s*<!--\s*figure\s+(\{.*\})\s*-->\s*$")
(def ^:private image-line #"^\s*!\[([^\]]*)\]\(([^)\s]+\.svg)\)\s*$")

(def ^:private pages #{:term :closure :why :network :vantage :signs})

(defn- spec-ok? [spec]
  (and (map? spec)
       (contains? pages (:page spec :term))
       (case (:page spec :term)
         :why     (seq? (:sentence spec))
         :network (and (symbol? (:calc spec)) (symbol? (:ctx spec))
                       (contains? #{nil 'graph 'timeline} (:draw spec)))
         :vantage (and (some? (:q spec)) (symbol? (:ctx spec)))
         :signs   (or (symbol? (:ctx spec)) (seq? (:ctx spec)))
         (some? (:term spec)))))

(defn page-figures
  "The figures on page `file`, as `{:file :line :spec :caption :src :block}`. `:block` is
  the opening line of the `run` block above the figure, and `:problem` says why a figure
  cannot be drawn."
  [file]
  (let [text  (slurp file)
        lines (vec (str/split-lines text))
        runs  (filter #(and (session/marked? %)
                            (= "clojure" (first (str/split (:info %) #"\s+"))))
                      (session/fenced-blocks file text))]
    (vec
     (for [[i line] (map-indexed vector lines)
           :let     [m (re-matches figure-comment line)]
           :when    m]
       (let [n    (inc i)
             img  (some->> (subvec lines (inc i)) (drop-while str/blank?) first
                           (re-matches image-line))
             spec (try (edn/read-string (second m)) (catch Exception _ nil))
             blk  (last (filter #(< (:end %) n) runs))]
         (cond-> {:file file :line n :spec spec}
           img                 (assoc :caption (nth img 1) :src (nth img 2))
           blk                 (assoc :block (:line blk))
           (nil? blk)          (assoc :problem "no clojure run block stands above it")
           (nil? img)          (assoc :problem "no SVG image line follows the comment")
           (not (spec-ok? spec)) (assoc :problem (str "the comment holds no EDN map with "
                                                      "a :term, a :sentence for :page :why, or "
                                                      "a :calc and :ctx for :page :network"))))))))

(defn problems
  "Every figure under `dirs` that cannot be drawn, as `file:line — problem`."
  [dirs]
  (for [f     (session/md-files dirs)
        fig   (page-figures (.getPath ^java.io.File f))
        :when (:problem fig)]
    (str (:file fig) ":" (:line fig) " — " (:problem fig))))

;; ---- drawing one -------------------------------------------------------------

(defn- url-enc [s] (URLEncoder/encode (str s) "UTF-8"))

(defn- browser-page
  "The HTML of the browser's page at `uri` with query `params` over `kb`, or nil."
  [kb uri params]
  (let [resp ((web/handler kb)
              {:request-method :get
               :uri            uri
               :query-string   (str/join "&" (for [[k x] params :when (some? x)]
                                               (str k "=" (url-enc x))))
               :headers        {"host" "localhost:3000"}
               :server-name    "localhost"
               :server-port    3000
               :scheme         :http
               :remote-addr    "127.0.0.1"})
        body (:body resp)]
    (when (= 200 (:status resp))
      (if (string? body) body (slurp body)))))

(def ^:private style
  "The browser's light-mode graph colours, the proof and vantage drawings' included, so the
  file renders on its own."
  (str "svg{background:#ffffff}"
       ".g-box{fill:#ffffff;stroke:currentColor;stroke-width:1}"
       ".g-label{font-family:'Vaelii Mono',ui-monospace,Menlo,monospace;font-size:13.5px;"
       "fill:currentColor}"
       ".g-node{color:#d45a02}.g-node.t-type{color:#886a0a}.g-node.t-ind{color:#4b20b6}"
       ".g-node.t-pred{color:#d45a02}.g-node.t-pred-n{color:#cb3815}"
       ".g-node.t-conn{color:#5b8a2b}.g-node.t-context{color:#1661c0}"
       ".g-node.t-num{color:#14151a}.g-node.t-var{color:#7b808c}"
       ".g-node.g-centre .g-box{fill:#ebe1fa;stroke-width:2}"
       ".g-edge polyline,.g-edge line{stroke:#6b7080;stroke-width:1.2;fill:none}"
       ".g-edge.g-genlCx polyline,.g-edge.g-genlCx line{stroke-dasharray:5 3}"
       ".g-edge.g-genl polyline,.g-edge.g-genlCx polyline,.g-edge.g-genl line,"
       ".g-edge.g-genlCx line{stroke:#1661c0}"
       ".g-edge.g-rel-disjoint polyline,.g-edge.g-rel-disjoint line{stroke:#b97800}"
       ".g-arrowhead{fill:#6b7080}.g-arrowhead.g-sub{fill:#1661c0}"
       ".g-arrowhead.g-disjoint{fill:#b97800}"
       ".g-frame{fill:none;stroke:#6b7080;stroke-width:1}"
       ".g-frame-label,.g-edge-label{font-family:'Vaelii Mono',ui-monospace,Menlo,monospace;"
       "font-size:12px;fill:#6b7080}"
       ".g-node.g-stated{color:#4b20b6}.g-node.g-derived{color:#0a7d5a}"
       ".g-node.g-rule{color:#2b2d33}.g-node.g-rule .g-box{fill:#ecece4}"
       ".g-node.g-out,.g-node.g-blocked{color:#7a7f8c}"
       ".g-node.g-out .g-box,.g-node.g-blocked .g-box,.g-edge.g-blocked polyline,"
       ".g-edge.g-blocked line{stroke-dasharray:4 3}"
       ".g-edge.g-blocked .g-edge-label{paint-order:stroke;stroke:#ffffff;stroke-width:3px;"
       "stroke-linejoin:round}"
       ".g-edge.g-unsat polyline,.g-edge.g-unsat line{stroke:#b97800;stroke-dasharray:5 3}"
       ".g-edge.g-unsat .g-edge-label{fill:#b97800}"
       ".g-node.g-unsat .g-box{stroke:#b97800;stroke-dasharray:5 3}"
       ".g-frame.g-unsat{stroke:#b97800;stroke-dasharray:5 3}.g-frame-label.g-unsat{fill:#b97800}"
       ".g-node.g-mark .g-box{fill:currentColor;fill-opacity:.35}"
       ".g-row{color:#6b7080}.g-row.g-stated{color:#4b20b6}.g-row.g-derived{color:#0a7d5a}"
       ".g-row-box{fill:#ffffff;stroke:currentColor;stroke-width:1}"
       ".g-row.g-out .g-row-box{stroke-dasharray:4 3}"
       ".g-row-note{font-family:'Vaelii Mono',ui-monospace,Menlo,monospace;font-size:12px;fill:#6b7080}"))

(defn- attr-escape [s]
  (-> s (str/replace "&" "&amp;") (str/replace "<" "&lt;") (str/replace ">" "&gt;")
      (str/replace "\"" "&quot;")))

(defn standalone
  "The browser's graph `svg` as a file: no links and no `<metadata>`, `caption` as its
  label, and the colours in a `<style>` of its own.  A static figure has no script to
  read a link or a node position."
  [svg caption]
  (let [label (attr-escape (str/replace caption #"[`*]" ""))]
    (-> svg
        (str/replace #"</?a\b[^>]*>" "")
        (str/replace #"<metadata\b[^>]*></metadata>" "")
        (str/replace #"aria-label=\"[^\"]*\"" (str "aria-label=\"" label "\""))
        (str/replace-first #"<svg\b[^>]*>" #(str % "<style>" style "</style>"))
        (str "\n"))))

(defn- page-of
  "The browser page figure `spec` names over `kb`, as `[uri params what]`, or a problem
  string."
  [kb {:keys [page term ctx dir sentence q] :or {page :term}}]
  (let [ctx-str (some-> ctx pr-str)]
    (case page
      :term    ["/term" [["q" (pr-str term)] ["ctx" ctx-str]] (pr-str term)]
      :closure ["/closure" [["dir" (or (some-> dir name) "genls")] ["q" (pr-str term)]
                            ["ctx" ctx-str]]
                (pr-str term)]
      :why     (if-let [h (v/handle-of kb sentence (or ctx 'CxUniverse))]
                 [(str "/why/" h) [["ctx" ctx-str]] (pr-str sentence)]
                 (str "no sentex stores " (pr-str sentence) " in " (or ctx 'CxUniverse)))
      :vantage ["/vantage" [["ctx" ctx-str] ["q" (pr-str q)]] (str (pr-str q) " at " ctx)]
      :signs   ["/signs" [["ctx" ctx-str]] (str "signs over " ctx-str)])))

;; ---- a constraint network and its timeline -------------------------------
;;
;; A `:page :network` figure is laid out here from `qualitative-network` with the
;; browser's own SVG primitives: a node per term, an edge per pair the calculus leaves
;; something other than its universe, and each connected part on a ring.

(def ^:private network-width
  "How wide a row of the network drawing runs before the next part starts a row under it."
  720)

(def ^:private network-label-cap
  "How many characters one line of a network edge's label holds."
  24)

(def ^:private timeline-unit
  "How many px a timeline gives one step of order, before a span label widens it."
  48)

(defn- print-key
  "A term's printed form, with the print bounds released."
  [t]
  (binding [*print-length* nil *print-level* nil *print-meta* false] (pr-str t)))

(defn- sort-by-once
  "`coll` as a vector ordered by `(f x)`, with `f` called once per element."
  [f coll]
  (mapv second (sort-by first (mapv (fn [x] [(f x) x]) coll))))

(defn- by-print-key
  "`coll` as a vector ordered by its elements' printed form."
  [coll]
  (sort-by-once print-key coll))

(defn- term-text
  "The text of a term for a graph label: a reified term as the expression it denotes, a
  compound term parenthesized, anything else its printed form. `seen` holds the reified
  constants on the path, so a stored `natFormula` that reaches its own constant ends the
  walk instead of overflowing the stack."
  ([kb t] (term-text kb t #{}))
  ([kb t seen]
   (cond
     (v/reified-term? t)
     (if-let [e (and (not (seen t)) (v/term-expression kb t))]
       (str "(" (str/join " " (map #(term-text kb % (conj seen t)) e)) ")")
       "(…)")

     (sequential? t) (str "(" (str/join " " (map #(term-text kb % seen) t)) ")")
     :else (print-key t))))

(defn- term-class
  "The role class of `t`, the class the browser colours a term by."
  [kb t]
  (let [role (v/term-role t)]
    (cond
      (not (symbol? t))    "t-num"
      (= role :variable)   "t-var"
      (= role :number)     "t-num"
      (= role :context)    "t-context"
      (= role :individual) "t-ind"
      (= role :predicate)  (if (some-> (v/relation-arity kb t) (>= 3)) "t-pred t-pred-n" "t-pred")
      (= role :type)       "t-type"
      :else                "t-ind")))

(defn- graph-node
  "A measured node of the picture: the term, its role class, and the whole term in a
  tooltip."
  [kb t]
  (let [text (term-text kb t)]
    (svg/measure {:term t :display text :class (term-class kb t) :title text})))

(defn- network-pairs
  "Each unordered pair of distinct nodes of `net` whose constraint is not `base`, the
  calculus's universe, as `[a b rels]` in print order."
  [{:keys [constraints]} base]
  (sort-by-once (fn [[a b]] [(print-key a) (print-key b)])
                (for [[[a b] rels] constraints
                      :when (and (neg? (compare (print-key a) (print-key b))) (not= rels base))]
                  [a b rels])))

(defn- network-parts
  "The connected parts of `nodes` under `pairs`, each a vector in print order, the parts
  ordered by their first node."
  [nodes pairs]
  (let [adj (reduce (fn [m [a b]] (-> m (update a (fnil conj #{}) b) (update b (fnil conj #{}) a)))
                    {} pairs)
        reach (fn [n] (loop [todo [n] got #{n}]
                        (if-let [m (peek todo)]
                          (let [new (remove got (adj m))]
                            (recur (into (pop todo) new) (into got new)))
                          got)))]
    (:parts (reduce (fn [{:keys [seen] :as acc} n]
                      (if (seen n)
                        acc
                        (let [part (reach n)]
                          (-> acc (update :seen into part) (update :parts conj (by-print-key part))))))
                    {:seen #{} :parts []}
                    (by-print-key nodes)))))

(defn- relation-label
  "A constraint as an edge label: its base relations by name in print order, wrapped at
  `network-label-cap` characters a line.  The empty set is `∅`."
  [rels]
  (if (empty? rels)
    "∅"
    (svg/wrap-text (str/join " " (sort (map name rels))) network-label-cap (count rels))))

(defn- network-scene
  "The network `net` as a scene for `svg/scene`, or nil when a part's labels find no
  room."
  [kb {:keys [nodes constraints unsatisfiable consistent?]} base]
  (let [pairs (network-pairs {:constraints constraints} base)
        bad   (into (into #{} (mapcat (fn [[a b]] [[a b] [b a]])) unsatisfiable)
                    (keep (fn [[ab rels]] (when (empty? rels) ab)))
                    constraints)
        edge  (fn [[a b rels]]
                (cond-> {:from a :to b :label (relation-label rels)
                         :undirected? (= rels (get constraints [b a]))}
                  (bad [a b]) (assoc :kind "g-unsat" :tone :disjoint)))
        parts (for [part (network-parts nodes pairs)
                    :let [in? (set part)]]
                (svg/ring-graph (mapv (fn [t]
                                        (cond-> (graph-node kb t)
                                          (bad [t t]) (update :class str " g-unsat")))
                                      part)
                                (into [] (comp (filter (comp in? first)) (map edge)) pairs)
                                network-width))]
    (when (every? some? parts)
      (let [scene (svg/pack parts network-width 32)]
        (cond-> scene
          (not consistent?)
          (svg/framed ["inconsistent: no arrangement satisfies every believed fact"]
                      "g-unsat"))))))

(defn- determined?
  "Whether `net` narrows every pair of the terms `part` to one base relation."
  [{:keys [constraints]} part]
  (every? (fn [[a b]] (= 1 (count (get constraints [a b]))))
          (for [[i a] (map-indexed vector part), b (drop (inc i) part)] [a b])))

(defn- dense-ranks
  "Each of `points` mapped to its place in the order `before?` puts them in: how many
  distinct places hold a point before it, so equal points share a place."
  [points before?]
  (let [below (into {} (for [p points] [p (count (filter #(before? % p) points))]))
        steps (vec (sort (distinct (vals below))))]
    (into {} (for [[p n] below] [p (.indexOf ^java.util.List steps n)]))))

(defn- endpoint-of
  "The interval `x` when `t` is `(StartFn x)` or `(EndFn x)` and `which` is `:start` or
  `:end` respectively, else nil."
  [t which]
  (when (and (seq? t) (= 2 (count t))
             (= (first t) ({:start 'StartFn :end 'EndFn} which)))
    (second t)))

(defn- timeline-lanes
  "One determined part of `net` as lanes `{:term :from :to}` in ranks, with `:at`, the
  endpoints each rank holds."
  [{:keys [calculus constraints]} part endpoints]
  (let [rel     (fn [a b] (first (get constraints [a b])))
        [pts before? lane-of]
        (if (= calculus :allen)
          [(for [x part, w [:start :end]] [x w])
           (fn [[x ex] [y ey]]
             (if (= x y)
               (and (= ex :start) (= ey :end))
               (= :before (get-in endpoints [(rel x y) [ex ey]]))))
           (fn [[x w]] [x w])]
          (let [part-set (set part)
                bar      (fn [t] (some (fn [w] (when-let [x (endpoint-of t w)]
                                                 (when (part-set (list (if (= w :start) 'EndFn 'StartFn) x))
                                                   [x w])))
                                       [:start :end]))]
            [part #(= :before (rel %1 %2)) (fn [t] (or (bar t) [t :start]))]))
        rank    (dense-ranks pts before?)
        lanes   (vals (reduce (fn [m p]
                                (let [[x w] (lane-of p)]
                                  (update m x (fn [l] (cond-> (or l {:term x :from (rank p) :to (rank p)})
                                                        (= w :start) (assoc :from (rank p))
                                                        (= w :end)   (assoc :to (rank p)))))))
                              {} pts))]
    {:lanes (sort-by-once (juxt :from :to (comp print-key :term)) lanes)
     :at    (group-by rank pts)}))

(defn- instants-at
  "The named instants `v/ask` finds for the endpoints `pts`, through `startOf` and `endOf`
  for an interval's, in print order."
  [kb ctx pts]
  (by-print-key
   (distinct
    (for [p pts
          t (if (vector? p)
              (let [[x w] p] (map '?i (v/ask kb (list (if (= w :start) 'startOf 'endOf) x '?i) ctx)))
              (if-let [[x w] (some #(when-let [x (endpoint-of p %)] [x %]) [:start :end])]
                (map '?i (v/ask kb (list (if (= w :start) 'startOf 'endOf) x '?i) ctx))
                [p]))]
      t))))

(defn- quantity-label
  "A `temporalDistance` answer as a span label: `(QuantityFn n unit)` as `n unit`."
  [q]
  (if (and (seq? q) (= 'QuantityFn (first q)) (= 3 (count q)))
    (str (second q) " " (nth q 2))
    (print-key q)))

(defn- timeline-spans
  "The metric distance between each two neighbouring ranks of `at`, where `v/ask`
  answers `temporalDistance` between an instant named at the first and one named at the
  second."
  [kb ctx at]
  (let [named (into {} (for [[r pts] at] [r (instants-at kb ctx pts)]))]
    (keep (fn [r]
            (first (for [a (named r), b (named (inc r))
                         :let [ds (by-print-key (distinct (map '?d (v/ask kb (list 'temporalDistance a b '?d) ctx))))]
                         :when (seq ds)]
                     {:from r :to (inc r) :label (quantity-label (first ds))})))
          (range (dec (count at))))))

(defn- timeline-scene
  "The timeline of an `allen` or `point` network: a band per part that fixes every pair's
  relation, a lane per term, an interval a bar and an instant a tick."
  [kb {:keys [calculus context nodes consistent?] :as net} base endpoints]
  (when (and consistent? (#{:allen :point} calculus))
    (let [parts (filter #(< 1 (count %)) (network-parts nodes (network-pairs net base)))
          fixed (filter #(determined? net %) parts)
          bands (for [part fixed
                      :let [{:keys [lanes at]} (timeline-lanes net part endpoints)]]
                  {:lanes (for [{:keys [term from to]} lanes
                                :let [nd (graph-node kb term)]]
                            {:node nd :from from :to to
                             :mark (-> (select-keys nd [:term :title])
                                       (assoc :class (str (:class nd) " g-mark")))})
                   :spans (timeline-spans kb context at)})
          scene (when (seq bands)
                  (svg/timeline bands {:unit timeline-unit :name-gap 16 :band-gap 28 :lane-gap 6}))]
      scene)))

(defn- network-svg
  "The SVG of a `:page :network` figure, or a problem string."
  [kb {:keys [calc ctx draw]}]
  (try
    (let [calculus (keyword (name calc))
          chosen   (first (filter #(= calculus (:calculus %)) (v/calculi)))]
      (if-not chosen
        (str "no calculus " calc)
        (let [net   (v/qualitative-network kb calculus ctx)
              scene (if (= 'timeline draw)
                      (timeline-scene kb net (:base chosen) (:endpoints chosen))
                      (network-scene kb net (:base chosen)))
              svg   (some-> scene (assoc :aria-label "") svg/scene)]
          (if svg
            (str (h/html {:mode :html} svg))
            (str "the " (name calculus) " network over " ctx " draws no graph")))))
    (catch Throwable t
      (str "the " (name calc) " network over " ctx " throws: " (ex-message t)))))

(defn- graph-svg
  "The SVG of the graph figure `spec` names in the browser page `html`: the graph inside
  the first `kb-graph-fig`'s box, not the orientation control drawn beside it."
  [html _spec]
  (->> (re-seq #"(?s)<figure class=\"kb-graph-fig\">.*?<div class=\"kb-graph-box\">(<svg\b.*?</svg>)" html)
       (map second)
       first))

(defn draw
  "The figure `fig` drawn over the session namespace `ns`, as `{:svg}`, or `{:problem}`."
  [ns {:keys [spec caption]}]
  (let [kb (some-> (ns-resolve ns (:kb spec 'kb)) deref)]
    (if (nil? kb)
      {:problem (str "the session defines no var " (:kb spec 'kb))}
      (if (= :network (:page spec))
        (let [drawn (network-svg kb spec)]
          (if (and (string? drawn) (str/starts-with? drawn "<svg"))
            {:svg (standalone drawn caption)}
            {:problem (str drawn)}))
        (let [at (page-of kb spec)]
          (if (string? at)
            {:problem at}
            (let [[uri params what] at
                  page (browser-page kb uri params)
                  svg  (some-> page (graph-svg spec))]
              (cond
                (nil? page) {:problem (str "the browser's page " uri " for " what " does not render")}
                (nil? svg)  {:problem (str "the browser's page " uri " draws no graph for " what)}
                :else       {:svg (standalone svg caption)}))))))))

(defn- target ^java.io.File [{:keys [file src]}]
  (io/file (.getParentFile (io/file file)) src))

(defn after-for
  "A fn from a `run` block to the `after` fn `session/run-block` calls for it, or nil
  when no figure stands under the block. The `after` fn draws each such figure, and
  writes its file when `write?`, else compares the drawing with the file."
  [write?]
  (let [figs (memoize (fn [file] (group-by :block (remove :problem (page-figures file)))))]
    (fn [blk]
      (when-let [fs (seq (get (figs (:file blk)) (:line blk)))]
        (fn [ns]
          (vec
           (for [f     fs
                 :let  [{:keys [svg problem]} (draw ns f)
                        out (target f)
                        msg (cond
                              problem
                              problem
                              write?
                              (do (io/make-parents out) (spit out svg)
                                  (println "wrote" (.getPath out))
                                  nil)
                              (not (.exists out))
                              (str (:src f) " does not exist; `lein figures` draws it")
                              (not= svg (slurp out))
                              (str (:src f) " differs from what "
                                   (if (= :network (:page (:spec f)))
                                     "vaelii.edu.figures draws"
                                     "the browser draws")
                                   "; `lein figures` redraws it"))]
                 :when msg]
             {:line (:line f) :message (str "figure: " msg)})))))))

(defn -main
  "Writes every figure file of the pages whose path contains one of `args` (every page
  when none is given), and exits 1 when a session or a figure fails."
  [& args]
  (let [select?  (if (seq args)
                   (fn [blk] (some #(str/includes? (:file blk) %) args))
                   (constantly true))
        failures (concat (problems session/text-dirs)
                         (session/failures-in session/text-dirs select? (after-for true)))]
    (doseq [f failures] (println f))
    (shutdown-agents)
    (System/exit (if (seq failures) 1 0))))
