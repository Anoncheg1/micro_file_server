(define-module (micro-file-server)
  #:use-module (guix packages)
  #:use-module (guix download)
  #:use-module (guix build-system pyproject)
  #:use-module (guix gexp)
  #:use-module (gnu packages check)
  #:use-module (gnu packages python-web)
  #:use-module (gnu packages python-xyz)
  #:use-module (guix licenses))

(define-public micro-file-server
  (package
    (name "micro-file-server")
    (version "0.5")
    (source
     (origin
       (method url-fetch)
       (uri (string-append
             "https://github.com/Anoncheg1/micro_file_server/archive/refs/tags/"
             "v" version ".tar.gz"))
       (sha256
        (base32
         "3ceff871396caf1d405f2611f49a397bc64c9e9620620ea60892f22015c12932"))))
    (build-system pyproject-build-system)
    (arguments
     (list
      #:tests? #f
      #:phases
      #~(modify-phases %standard-phases
          (add-after 'install 'install-assets
            (lambda* (#:key outputs #:allow-other-keys)
              (let* ((out (assoc-ref outputs "out"))
                     (share (string-append out "/share/micro-file-server"))
                     (man (string-append out "/share/man/man1")))
                (mkdir-p man)
                (install-file "micro-file-server.1" man)
                (mkdir-p share)
                (copy-recursively ".cert" share)))))))
    (propagated-inputs
     (list python-flask python-jinja2 python-werkzeug))
    (synopsis "Micro HTTP file and upload server")
    (description
     "Micro-file-server is a small Flask-based HTTP file server with directory
listing and upload support.")
    (home-page "https://github.com/Anoncheg1/micro_file_server")
    (license agpl3+)))
