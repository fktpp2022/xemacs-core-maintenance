;;; pkg-build.el --- Automate building XEmacs packages for release.

;; Copyright (C) 2002 Steve Youngs

;; RCS: $Id$
;; Author:        Steve Youngs <youngs@xemacs.org>
;; Maintainer:    Steve Youngs <youngs@xemacs.org>
;; Created:       2002-04-07
;; Last-Modified: <2002-04-12 09:45:41 (steve)>
;; Keywords:      maint packages

;; This file is part of XEmacs

;; XEmacs is free software; you can redistribute it and/or modify
;; it under the terms of the GNU General Public License as published by
;; the Free Software Foundation; either version 2 of the License, or
;; (at your option) any later version.

;; XEmacs is distributed in the hope that it will be useful,
;; but WITHOUT ANY WARRANTY; without even the implied warranty of
;; MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
;; GNU General Public License for more details.

;; You should have received a copy of the GNU General Public License
;; along with this program; if not, write to the Free Software
;; Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307 USA


;;; Commentary:
;;
;;  This is far from finished.  The intention here is to automate as
;;  much as possible the work of the XEmacs Package Release Manager.  It
;;  can build single or multiple packages (including Sumo), incrementing
;;  version numbers and writing appropriate ChangeLogs and committing
;;  those changes to CVS.  It GnuPG signs the package-index file and
;;  uploads everything to ftp.xemacs.org.

;;  Currently implemented features:
;;
;;     - Increment Makefile $VERSION
;;     - Write ChangeLog entry for incremented Makefile $VERSION

;;; Code:
(defgroup pkg-build nil
  "Preparing XEmacs packages for release."
  :prefix "pkg-"
  :group "package-tools")

(defcustom pkg-std-packages
  '("Sun" "ada" "apel" "auctex" "bbdb" "build" "c-support" "calc"
    "calendar" "cc-mode" "clearcase" "cookie" "crisp" "debug" "dictionary"
    "dired" "edebug" "ediff" "edit-utils" "edt" "efs" "eieio" "elib" "emerge"
    "eshell" "ess" "eterm" "eudc" "footnote" "forms" "frame-icon" "fsf-compat"
    "games" "gnats" "gnus" "hm--html-menus" "ibuffer" "idlwave" "igrep"
    "ilisp" "ispell" "jde" "liece" "mail-lib" "mailcrypt" "mew" "mh-e" "mine"
    "misc-games" "mmm-mode" "net-utils" "os-utils" "pc" "pcl-cvs" "pcomplete"
    "prog-modes" "ps-print" "psgml" "reftex" "rmail" "scheme" "semantic"
    "sgml" "sh-script" "sieve" "slider" "sounds-au" "sounds-wav" "speedbar"
    "strokes" "supercite" "texinfo" "text-modes" "textools" "time" "tm"
    "tooltalk" "tpu" "tramp" "vc" "vc-cc" "vhdl" "view-process" "viper" "vm"
    "w3" "xemacs-base" "xemacs-devel" "xslide" "xslt-process" "zenirc")
  "A list of all standard (non-Mule) packages."
  :group 'pkg-build
  :type '(repeat string)
  :tag "Standard Packages"
  :link '(info-link "(xemacs)Available Packages"))

(defcustom pkg-mule-packages
  '("edict" "egg-its" "latin-unity" "leim" "locale" "lookup"
    "mule-base" "mule-ucs" "skk")
  "A list of all Mule packages."
  :group 'pkg-build
  :type '(repeat string)
  :link '(info-link "(xemacs)Available Packages"))


(defcustom pkg-base-directory
  (expand-file-name "~/programming/XEmacs/packages/")
  "Base directory of the XEmacs packages source."
  :group 'pkg-build
  :type 'directory)

(defcustom pkg-std-directory
  (concat pkg-base-directory "xemacs-packages/")
  "Parent directory of standard packages."
  :group 'pkg-build
  :type 'directory)

(defcustom pkg-mule-directory
  (concat pkg-base-directory "mule-packages/")
  "Parent directory of Mule packages."
  :group 'pkg-build
  :type 'directory)

(defun pkg-increment-version (&rest packages)
  "Increment the package's version.

It increments \"VERSION =\" in the Makefile and writes a new ChangeLog
entry.  

Argument PACKAGES is a list of one or more XEmacs packages to operate
on."
  (interactive)
  (let ((package)
	(packages))
    (while (not (string= package ""))
      (setq package (read-string "Enter package: "))
      (if (not (string= package ""))
	  (setq packages (push package packages))))
    (while packages
      (cond 
       ((member (car packages) pkg-std-packages)
	(set-buffer (find-file (concat pkg-std-directory
				       (car packages)
				       "/Makefile"))))
       ((member (car packages) pkg-mule-packages)
	(set-buffer (find-file (concat pkg-mule-directory
				       (car packages)
				       "/Makefile"))))
       (t
	(error (format "%s is not a valid package" (nth 0 packages)))))
      (goto-char (point-min))
      (re-search-forward "VERSION = " nil t)
      (re-search-forward ".*$" (eolp) t)
      (let* ((oldver (match-string 0))
	     (incver (+ 0.01 (string-to-number oldver))))
	(replace-match (format "%.2f" incver))
	(save-buffer (current-buffer))
	(add-change-log-entry nil nil nil t)
	(insert
	 (format "XEmacs package %.2f released." incver))
	(change-log-exit)
	(kill-buffer (current-buffer)))
      (setq packages (cdr packages)))))
  


(provide 'pkg-build)

;;; pkg-build.el ends here

;Local Variables:
;time-stamp-start: "Last-Modified:[ 	]+\\\\?[\"<]+"
;time-stamp-end: "\\\\?[\">]"
;time-stamp-line-limit: 10
;time-stamp-format: "%4y-%02m-%02d %02H:%02M:%02S (%u)"
;End:
