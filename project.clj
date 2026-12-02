;; SPDX-License-Identifier: CC-BY-NC-SA-4.0
;; Copyright © 2026 Vaelii LLC and the Vaelii contributors.
(defproject com.vaelii/vaelii-edu "0.36.1-SNAPSHOT"
  :description "The Vaelii textbook and courses, and the runner for their sessions."
  :url "https://github.com/vaelii/vaelii-edu"
  :license {:name "CC-BY-NC-SA-4.0"
            :url "https://creativecommons.org/licenses/by-nc-sa/4.0/"}
  :min-lein-version "2.10.0"
  ;; The engine is a checkout dependency. The released jar names the engine's dependency
  ;; graph, and Leiningen puts the `src/` and `resources/` of `checkouts/vaelii` ahead of
  ;; the jar on the classpath, so the sessions run the engine at the checkout's revision.
  ;; Sharing only those two paths keeps the checkout's build output off the classpath.
  :dependencies [[org.clojure/clojure "1.12.7"]
                 [com.vaelii/vaelii "0.36.0"]]
  :checkout-deps-shares ^:replace [:source-paths :resource-paths]
  :source-paths ["src"]
  :resource-paths []
  :test-paths ["test"]
  ;; `lein figures` redraws every figure file (vaelii.edu.figures).
  :aliases {"figures" ["run" "-m" "vaelii.edu.figures"]}
  ;; The engine's own flags: a stack trace on every repeated throw, JNA's native access,
  ;; and from JDK 23 nippy's `sun.misc.Unsafe` access without a warning. `-Xmx8g` caps
  ;; the heap, which is otherwise a quarter of physical memory. A `JVM_OPTS` naming
  ;; `-Xmx` keeps its own heap, because leiningen places `JVM_OPTS` before these flags
  ;; and the JVM takes the last `-Xmx`.
  :jvm-opts ~(let [major (Integer/parseInt
                          (re-find #"\d+" (System/getProperty "java.specification.version")))]
               (cond-> ["-XX:-OmitStackTraceInFastThrow" "--enable-native-access=ALL-UNNAMED"]
                 (<= 23 major) (conj "--sun-misc-unsafe-memory-access=allow")
                 (not (re-find #"-Xmx" (str (System/getenv "JVM_OPTS")))) (conj "-Xmx8g"))))
