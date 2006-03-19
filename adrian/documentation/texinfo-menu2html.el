(defun texinfo-menu2html ()
  "Create HTML fragment for
xemacsweb/Documentation/packages/html/index.content from info buffer."
  (interactive)
  (if (get-buffer "*info*")
      (message "*info* exists, please kill buffer first")
    (with-output-to-temp-buffer
        "*packages html index fragment*"
      (princ
       (with-temp-buffer
         (with-string-as-buffer-contents
             (with-current-buffer
                 (or (info) "*info*")
               (let (text)
                 (goto-char (point-min))
                 (search-forward-regexp "Other Documentation:\n")
                 (setq text (buffer-substring (point) (point-max)))
                 (kill-buffer "*info*")
                 text))
           ;; entry = $2
           ;; file = $4
           ;; node = $5
           ;; descrtiption = $7
           (goto-char (point-min))
           (replace-regexp "^\\*\\ \\(\\([^:]+\\):\\s-*\\)?\\((\\([^)]+\\))\\)?\\([^:,.	]+\\)?\\([:,. 	]+\\(.+\\(\n[ 	]+.+\\)*\\)\\)?" "    <tr>\n      <td valign=\"top\" nowrap=\"nowrap\">* \\2: (<a href=\"\\4.html\">\\4</a>).</td>\n      <td>\\7</td>\n    </tr>\n" nil)
           (let ((sort-fold-case t))
             (sort-regexp-fields nil "\n    <tr>\n      <td valign=\"top\" nowrap=\"nowrap\">\\*.*<a href=.+>\\(.+\\)</a>.*</td>\n      <td>.+</td>\n    </tr>\n" "\\1" (point) (point-max)))
           (goto-char (point-min))
           (replace-regexp "\\([^ >]\\)\\s-*\n\\s-+\\([^ <]\\)" "\\1 \\2" nil)
           (buffer-string)))))))
