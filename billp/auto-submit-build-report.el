(require 'build-report)

(defun auto-submit-build-report (&rest args)
  "Composes a fresh mail message with the contents of the built XEmacs
Installation file and excerpts from XEmacs make output.
`compose-mail' is used to create the mail message.  Point is left at
the beginning of the mail text.  You may add some personal notes if
you like and send the report.
See also
  `compose-mail', `mail-user-agent',
  `build-report-destination',
  `build-report-keep-regexp',
  `build-report-delete-regexp',
  `build-report-make-output-dir',
  `build-report-make-output-files', and
  `build-report-installation-file'."
  ;; `interactive' form returns value for formal parameter `args'.
  (interactive
   (let (prompt
         hist
         arg
         (prompts build-report-prompts))
     (progn
       (while prompts
         (defvar hist)
         (setq prompt (caar prompts))
         (setq hist (cdar prompts))
         ;; `build-report-prompts' used to be a list of lists, the
         ;; first element of each list being the prompt, the rest being
         ;; the history.  The history is now in a separate list.  We
         ;; better check for that.
         (if (listp (car hist))
             (setq hist (car hist)))
         (setq prompts (cdr prompts))
         (setq arg (cons (read-string prompt "" 'hist) arg)))
       arg)))
  (save-excursion
    (if (file-exists-p build-report-installation-file)
        (multiple-value-bind
            (major minor beta codename configuration)
            (build-report-installation-data build-report-installation-file)
          (setq build-report-subject
                (format "[%%s] XEmacs %s.%s%s \"%s\", %s"
                        major minor beta codename configuration)))
      (multiple-value-bind
          (major minor beta codename)
          (build-report-version-file-data build-report-version-file)
        (setq build-report-subject
              (format "[%%s] XEmacs %s.%s%s \"%s\", %s"
                      major minor beta codename system-configuration))))
    (compose-mail
     ;; `build-report-destination' used to be a single string, so
     ;; let's test if we really get a list of destinations.
     (if (listp build-report-destination)
	 (car build-report-destination)
       build-report-destination)
     (apply 'format build-report-subject args)
     nil
     nil
     nil
     nil
     nil)
    (let* ((report-begin (point))
           (files (reverse (build-report-make-output-get)))
           (file (car files)))
      (while file
        (if (file-exists-p file)
            (insert (build-report-insert-make-output report-begin file))
          (insert (format "%s not found!\n" file)))
        (insert "\n")
        (setq files (cdr files))
        (setq file (car files)))
      (if (file-exists-p build-report-installation-file)
          (insert (build-report-insert-installation-file
                   report-begin
                   build-report-installation-insert-all))
        (insert (format "%s not found!\n" build-report-installation-file)))
;;;       (when (and (>= major 21) (>= minor 2) (or (null beta) (>= beta 32)))
;;;         (insert "\n")
;;;         (insert (build-report-insert-config-inc report-begin)))
      (insert "\n")
      (insert (build-report-insert-header report-begin))
      (goto-char report-begin))
    (mail-send-and-exit nil)))

(setq build-report-destination "xemacs-buildreports@xemacs.org")
;(setq build-report-destination "wmperry@hel.bp.aventail.com")

(auto-submit-build-report (or (getenv "XEMACS_SUCCESSP") "Failure"))
