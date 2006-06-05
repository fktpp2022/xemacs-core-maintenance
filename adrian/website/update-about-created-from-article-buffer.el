; Adrian Aichner <adrian@xemacs.org>, The XEmacs Project, 2002-08-18.

(defun update-about-created-from-article-buffer ()
  "Updates buffer \"created.content\" with entry for URL: and TITLE:
  fields in \"*Article*\" buffer."
  (interactive)
  (let (from
        subject
        to
        date
        organization
        message-id
        url
        title
        insert-point
        ;; #### This avoids activating region in buffer current when
        ;; this defun is invoked.
        (zmacs-region-stays nil))
    (with-current-buffer "*Article*"
      (setq from (mail-fetch-field "from"))
      (setq subject (mail-fetch-field "subject"))
      (setq to (mail-fetch-field "to"))
      (setq date (mail-fetch-field "date"))
      (setq organization (mail-fetch-field "organization"))
      (setq message-id (mail-fetch-field "message-id"))
      (setq url (mail-fetch-field "url"))
      (setq title (mail-fetch-field "title")))
    (with-current-buffer "created.content"
      (goto-char (point-max))
      (search-backward-regexp "^\\s-+<li>")
      (sgml-forward-element)
      (setq insert-point (point))
      (insert (format "\n<!-- From: %s -->" from))
      (insert (format "\n<!-- Subject: %s -->" subject))
      (insert (format "\n<!-- To: %s -->" to))
      (insert (format "\n<!-- Date: %s -->" date))
      (insert (format "\n<!-- Organization: %s -->" organization))
      (insert (format "\n<!-- Message-ID: %s -->" message-id))
      (insert (format "\n    <li>\n<a href=\"%s\">%s</a></li>" url title))
      ;; #### Find a way to indent file (except for the initial
      ;; Genpage keywords) without using region!
      (mark-whole-buffer)
      (search-forward-regexp "\n\n")
      ;; APA: indent-region-or-balanced-expression is new in 21.5,
      ;; expand its definition for compatibility with 21.4.
      ;; (indent-region-or-balanced-expression)
      (if (region-active-p)
          (indent-region (region-beginning) (region-end) nil)
        (indent-balanced-expression)))))
