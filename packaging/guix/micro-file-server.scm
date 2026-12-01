(define-module (micro-file-server)
  #:use-module (guix packages)
  #:use-module (guix download)
  #:use-module (guix build-system copy)
  #:use-module (guix gexp)
  #:use-module (gnu packages bash)
  #:use-module (gnu packages python)
  #:use-module (gnu packages python-crypto)
  #:use-module (gnu packages python-web)
  #:use-module (gnu packages python-xyz)
  #:use-module (guix licenses))

(define %wrapper-file
  (local-file
   (string-append (dirname (current-filename)) "/wrapper.py")))

(define-public micro-file-server
  (let ((wrapper %wrapper-file))
    (package
      (name "micro-file-server")
      (version "0.6")
      (source
       (origin
         (method url-fetch)
         (uri (string-append
               "https://github.com/Anoncheg1/micro_file_server/archive/refs/tags/"
               "v" version ".tar.gz"))
         (sha256
          (base32
           "REPLACE_WITH_52_CHAR_NIX_BASE32_HASH"))))
      (build-system copy-build-system)
      (arguments
       (list
        #:modules '((guix build copy-build-system)
                    (guix build utils)
                    (srfi srfi-1))
        #:install-plan
        ''(("micro-file-server.1" "share/man/man1/")
           (".cert" "share/micro-file-server/.cert"))
        #:phases
        #~(modify-phases %standard-phases
            (add-after 'install 'install-app-and-wrapper
              (lambda* (#:key inputs outputs #:allow-other-keys)
                (let* ((out (assoc-ref outputs "out"))
                       (python (assoc-ref inputs "python"))
                       (pkg-dir (string-append out "/lib/micro-file-server/micro_file_server"))
                       (script (string-append out "/bin/micro-file-server"))
                       (dep-dirs
                        (filter file-exists?
                                (map (lambda (name) (assoc-ref inputs name))
                                     '("python-flask"
                                       "python-jinja2"
                                       "python-werkzeug"
                                       "python-cryptography"
                                       "gunicorn"))))
                       (py-paths
                        (cons (string-append out "/lib/micro-file-server")
                              (append-map
                               (lambda (dir)
                                 (find-files (string-append dir "/lib")
                                             "^site-packages$"
                                             #:directories? #t))
                               (filter (lambda (d) (file-exists? (string-append d "/lib")))
                                       dep-dirs))))
                       (bin-paths
                        (filter file-exists?
                                (map (lambda (d) (string-append d "/bin"))
                                     (cons python dep-dirs)))))
                  (mkdir-p pkg-dir)
                  (copy-file "micro_file_server/__main__.py"
                             (string-append pkg-dir "/__main__.py"))
                  (with-output-to-file (string-append pkg-dir "/__init__.py")
                    (const #t))

                  (mkdir-p (dirname script))
                  (copy-file #$wrapper script)
                  (chmod script #o755)
                  (wrap-program script
                    `("PYTHONPATH" ":" = ,py-paths)
                    `("PATH" ":" = ,bin-paths)))))))))
      (inputs
       (list bash-minimal
             python
             python-flask
             python-jinja2
             python-werkzeug
             python-cryptography
             gunicorn))
      (synopsis "Micro HTTP file and upload server")
      (description
       "Micro-file-server is a small Flask-based HTTP file server with directory
listing and upload support.")
      (home-page "https://github.com/Anoncheg1/micro_file_server")
      (license agpl3+))))
