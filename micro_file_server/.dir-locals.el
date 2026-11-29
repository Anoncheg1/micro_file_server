((python-ts-mode
  . (
     (outline-regexp . "# {{{")
     (eval . (when (fboundp 'my/outline-small-init)
               (my/outline-small-init)
               (outline-hide-body)
               )))))
