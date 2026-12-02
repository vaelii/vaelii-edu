;; SPDX-License-Identifier: CC-BY-NC-SA-4.0
;; Copyright © 2026 Vaelii LLC and the Vaelii contributors.
(ns vaelii.edu.figures
  "Draws the figures of the pages under `textbook/` and `courses/`. A figure is an HTML
  comment holding an EDN map, then an SVG image line:

      <!-- figure {:term dog :ctx CxPets} -->
      ![Caption sentence.](figures/name.svg)

  The figure is the first graph a page of the KB browser draws, read from context `:ctx`
  (the browser's default when absent). `:page` names the page: `:term` (the default) is
  the term page's concept graph of `:term`, `:closure` the drawing of every supertype of
  `:term` (`:dir` `genls`, the default) or every subtype (`specs`), `:why` the proof of
  `:sentence` as stored in `:ctx`, `:network` the constraint network calculus `:calc`
  computes over `:ctx` (`:draw timeline` its timeline instead of its graph), `:vantage` the
  sentence or term `:q` as `:ctx` and the contexts around it read it, and `:signs` the sign
  network over `:ctx`, a context name or a ground context application. The KB is
  the one in the var `kb` (or the var `:kb` names) of the nearest `clojure run` block
  above the comment, as that session left it.
  The browser draws it through `vaelii.web/handler`. The file holds the graph's SVG with
  the term colours in a `<style>` of its own and the caption as its label.

  `lein test` fails a figure whose file differs from the drawing. `lein figures` writes
  every figure file; `lein figures <substring>…` writes the figures of the pages whose
  path contains one."
  (:require [clojure.edn :as edn]
            [clojure.java.io :as io]
            [clojure.string :as str]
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
       ".g-label{font-family:Hasklig,ui-monospace,Menlo,monospace;font-size:13.5px;"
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
       ".g-frame-label,.g-edge-label{font-family:Hasklig,ui-monospace,Menlo,monospace;"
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
       ".g-row-note{font-family:Hasklig,ui-monospace,Menlo,monospace;font-size:12px;fill:#6b7080}"))

(defn- attr-escape [s]
  (-> s (str/replace "&" "&amp;") (str/replace "<" "&lt;") (str/replace ">" "&gt;")
      (str/replace "\"" "&quot;")))

(defn standalone
  "The browser's graph `svg` as a file: no links, `caption` as its label, and the
  colours in a `<style>` of its own."
  [svg caption]
  (let [label (attr-escape (str/replace caption #"[`*]" ""))]
    (-> svg
        (str/replace #"</?a\b[^>]*>" "")
        (str/replace #"aria-label=\"[^\"]*\"" (str "aria-label=\"" label "\""))
        (str/replace-first #"<svg\b[^>]*>" #(str % "<style>" style "</style>"))
        (str "\n"))))

(defn- page-of
  "The browser page figure `spec` names over `kb`, as `[uri params what]`, or a problem
  string."
  [kb {:keys [page term ctx dir sentence calc q] :or {page :term}}]
  (let [ctx-str (some-> ctx pr-str)]
    (case page
      :term    ["/term" [["q" (pr-str term)] ["ctx" ctx-str]] (pr-str term)]
      :closure ["/closure" [["dir" (or (some-> dir name) "genls")] ["q" (pr-str term)]
                            ["ctx" ctx-str]]
                (pr-str term)]
      :why     (if-let [h (v/handle-of kb sentence (or ctx 'CxUniverse))]
                 [(str "/why/" h) [["ctx" ctx-str]] (pr-str sentence)]
                 (str "no sentex stores " (pr-str sentence) " in " (or ctx 'CxUniverse)))
      :network ["/network" [["ctx" ctx-str] ["calc" (name calc)]] (str calc " over " ctx)]
      :vantage ["/vantage" [["ctx" ctx-str] ["q" (pr-str q)]] (str (pr-str q) " at " ctx)]
      :signs   ["/signs" [["ctx" ctx-str]] (str "signs over " ctx-str)])))

(defn- graph-svg
  "The SVG of the graph figure `spec` names in the browser page `html`: the first
  `kb-graph-fig`, or for `:page :network` the one whose label names the network or
  (`:draw timeline`) the timeline."
  [html {:keys [page draw]}]
  (let [svgs (map second (re-seq #"(?s)<figure class=\"kb-graph-fig\">.*?(<svg\b.*?</svg>)"
                                 html))]
    (if (= :network page)
      (let [word (if (= 'timeline draw) " timeline over " " network over ")]
        (first (filter #(some-> (re-find #"aria-label=\"[^\"]*\"" %) (str/includes? word))
                       svgs)))
      (first svgs))))

(defn draw
  "The figure `fig` drawn over the session namespace `ns`, as `{:svg}`, or `{:problem}`."
  [ns {:keys [spec caption]}]
  (let [kb (some-> (ns-resolve ns (:kb spec 'kb)) deref)
        at (when kb (page-of kb spec))]
    (cond
      (nil? kb)     {:problem (str "the session defines no var " (:kb spec 'kb))}
      (string? at)  {:problem at}
      :else
      (let [[uri params what] at
            page (browser-page kb uri params)
            svg  (some-> page (graph-svg spec))]
        (cond
          (nil? page) {:problem (str "the browser's page " uri " for " what " does not render")}
          (nil? svg)  {:problem (str "the browser's page " uri " draws no graph for " what)}
          :else       {:svg (standalone svg caption)})))))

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
                              (str (:src f) " differs from what the browser draws; "
                                   "`lein figures` redraws it"))]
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
