;; SPDX-License-Identifier: CC-BY-NC-SA-4.0
;; Copyright © 2026 Vaelii LLC and the Vaelii contributors.
(ns vaelii.edu.sessions-test
  "Runs every ```clojure run block under `textbook/` and `courses/` as a session
  (`vaelii.edu.session`), and compares every figure under a session with what the KB
  browser draws (`vaelii.edu.figures`). The fixture pages under
  `test-resources/sessions/` test the runner itself."
  (:require [clojure.java.io :as io]
            [clojure.string :as str]
            [clojure.test :refer [deftest is testing]]
            [vaelii.edu.figures :as figures]
            [vaelii.edu.session :as session]))

;; ---- the text ------------------------------------------------------------

(deftest a-marker-the-runner-does-not-know-is-a-typo
  ;; `clojure runn` would otherwise be a block that never runs and reports nothing
  (let [unknown (for [blk  (session/clojure-blocks session/text-dirs)
                      word (session/markers blk)
                      :when (not (contains? session/known-markers word))]
                  (str (:file blk) ":" (:line blk) "  " (pr-str word)))]
    (is (empty? unknown)
        (str "an unknown word in a ```clojure fence's info string; the words are "
             (pr-str session/known-markers) ":\n" (str/join "\n" unknown)))))

(deftest a-block-with-reach-beyond-its-own-stores-carries-no-marker
  ;; `vaelii.client` needs a server, and `set-log-level` changes the whole process
  (let [reaching (for [blk   (session/clojure-blocks session/text-dirs)
                       :when (and (session/marked? blk)
                                  (or (str/includes? (:body blk) "vaelii.client")
                                      (str/includes? (:body blk) "set-log-level")))]
                   (str (:file blk) ":" (:line blk)))]
    (is (empty? reaching)
        (str "a block that reaches a server or the process-wide log level carries `run`:\n"
             (str/join "\n" reaching)))))

(deftest every-figure-names-a-term-an-image-and-a-session
  (let [problems (figures/problems session/text-dirs)]
    (is (empty? problems) (str/join "\n" problems))))

(deftest every-session-in-the-text-runs-and-every-figure-is-what-the-browser-draws
  (is (.isDirectory (io/file "textbook"))
      "the scan reads relative paths, and the working directory is not the project root")
  (let [failures (session/failures-in session/text-dirs session/selected?
                                      (figures/after-for false))]
    (is (empty? failures) (str/join "\n" failures))))

;; ---- the runner, on the fixture pages under test-resources/sessions/ -----

(def ^:private fixtures "test-resources/sessions/")

(defn- fixture-failures [page]
  (vec (session/failures-in [(str fixtures page)] (constantly true)
                            (figures/after-for false))))

(deftest the-runner-passes-a-session-whose-results-hold
  (is (= [] (fixture-failures "pass.md"))))

(deftest the-runner-reports-a-wrong-result-at-the-line-of-its-form
  (is (= ["test-resources/sessions/wrong-result.md:11 — `;=>` says false, the form returns true"]
         (fixture-failures "wrong-result.md"))))

(deftest the-runner-reports-a-throwing-form-at-its-line-and-stops-the-block
  (let [[failure & more] (fixture-failures "throws.md")]
    (is (str/starts-with? failure "test-resources/sessions/throws.md:10 — the form throws: ExceptionInfo"))
    (is (empty? more) "a form after the throw ran")))

(deftest a-starter-session-sees-the-shipped-kb-and-no-other-sessions-writes
  (testing "the second block opens the starter after the first wrote into its copy"
    (is (= [] (fixture-failures "starter.md")))))

(deftest a-figure-is-the-browser-drawing-over-the-session-above-it
  (testing "the committed figure matches the drawing"
    (is (= [] (fixture-failures "figure.md"))))
  (testing "the file holds the graph's terms, its caption and its own colours"
    (let [svg (slurp (io/file fixtures "figures/pets.svg"))]
      (is (str/includes? svg ">dog<"))
      (is (str/includes? svg ">canine<"))
      (is (str/includes? svg "aria-label=\"A dog is a canine, and dog and cat are disjoint.\""))
      (is (str/includes? svg "<style>"))
      (is (not (str/includes? svg "<a ")))))
  (testing "a proof figure draws the conclusion, the rule and the stated premise"
    (let [svg (slurp (io/file fixtures "figures/pets-why.svg"))]
      (is (str/includes? svg "(flies Tweety)"))
      (is (str/includes? svg "(bird Tweety)"))
      (doseq [kind ["g-derived" "g-rule" "g-stated"]]
        (is (str/includes? svg (str "g-node " kind)) kind))))
  (testing "a network figure draws the network's graph, and :draw timeline its timeline"
    (let [graph    (slurp (io/file fixtures "figures/days-network.svg"))
          timeline (slurp (io/file fixtures "figures/days-timeline.svg"))]
      (doseq [svg [graph timeline], term [">Morning1<" ">Day1<" ">Night1<"]]
        (is (str/includes? svg term) term))
      (is (str/includes? graph "g-edge-label"))
      (is (str/includes? timeline "g-mark"))))
  (testing "a vantage figure draws a card per context, a row the context does not believe dashed"
    (let [svg (slurp (io/file fixtures "figures/story-vantage.svg"))]
      (is (str/includes? svg "g-node g-card t-context g-centre"))
      (is (str/includes? svg "g-row g-stated"))
      (is (str/includes? svg "g-row g-out"))
      (is (str/includes? svg "hidden by"))))
  (testing "a sign figure draws a quantity per node, stated or derived, and the sum as an operator"
    (let [svg (slurp (io/file fixtures "figures/bath-signs.svg"))]
      (is (str/includes? svg ">NetFlow1<"))
      (doseq [kind ["g-stated" "g-derived" "g-rule"]]
        (is (str/includes? svg (str "g-node " kind)) kind)))))

(deftest a-figure-the-browser-draws-differently-fails-with-its-line
  (is (= ["test-resources/sessions/figure-stale.md:14 — figure: figures/stale.svg differs from what the browser draws; `lein figures` redraws it"]
         (fixture-failures "figure-stale.md"))))
