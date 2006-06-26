; Adrian Aichner <adrian@xemacs.org>, The XEmacs Project, 2006-06-04.

(defun apa-linklint-compilation-finish-function
  (buffer message)
  (with-current-buffer
      buffer
    (goto-char (point-min))
    (sort-numeric-fields
     5
     (re-search-forward "^Compilation started.+\n" nil nil nil buffer)
     (and (goto-char (point-max buffer))
          (re-search-backward "\n\n" nil nil nil buffer)))
    (if (fboundp 'apa-save-compilation)
        (apa-save-compilation nil))))

(defun apa-linklint-compilation-mode-hook
  nil
  (make-variable-buffer-local
   'compilation-finish-function)
  (setq compilation-finish-function
        'apa-linklint-compilation-finish-function)
  (insert
   (format "Compilation started at %s %+.4d (%s)\n"
           (current-time-string)
           (/
            (nth 0
                 (current-time-zone))
            36)
           (nth 1
                (current-time-zone)))))

(defun apa-linklint-were-ok-urlsum ()
  "Search linklint urlsum.txt files for number of links that \"were ok, \".

Files are searched recursively in current directory by `igrep-find'.
The resulting igrep buffer is sorted by number of failed links and
offered to be saved by use of `apa-save-compilation'.
"
  (interactive)
  (save-excursion
    (let ((compilation-mode-hook
           'apa-linklint-compilation-mode-hook))
      (igrep-find "grep" "were ok, " '("urlsum.txt") "-Pi"))))

(defun apa-linklint-sort-paragraph-by-failed ()
"Sort paragraphs in buffer by number of failed urls, in reverse order.

Buffer is assumed to contain the contents of a urlfailF.txt linklint file."
  (interactive)
  (sort-regexp-fields-numerically t "^\\(.+\n\\)+[ ]+had \\([0-9]+\\) failed.+\n\\(.+\n\\)+" "\\2" (point-min) (point-max)))
