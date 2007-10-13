
; Adrian Aichner <adrian@xemacs.org>, The XEmacs Project, 2005-10-22.
; Hopefully someday this code will allow me to quickly sync
; information between
; xemacs/lisp/package-get.el
; and
; xemacsweb/Releases/index.content

; TODO:
; Handle sites with missing beta directories (use xemacs-21.5 instead).
; Substitution rule can take care of this.

; DONE: 2005-10-23
; xemacsweb/Download/index.content
;-> Feature link to Releases/index.content more prominently!

; DONE: 2005-10-22
; xemacsweb/Documentation/packageGuide.content
;-> LINK to package info instead!

; DONE: 2005-10-22
; xemacsweb/Install/index.content
;-> LINK to package info instead!

; 2007-08-18
; HTTP Exceptions (only ftp available!):
(defconst package-get-2-download-sites-ftp-only-regexp
  (regexp-opt
   '(
     "ftp.cn.xemacs.org"
     "ftp.nrc.ca"
     "ftp.pasteur.fr"
     "mirror.cict.fr"
     "xemacs.xmundo.net"
     ) 'words))

(defconst package-get-2-download-sites-output-root-directory
  "c:\\Hacking\\cvs.xemacs.org\\XEmacs\\xemacsweb\\"
  "Put output files of `package-get-2-download-sites' in hierarchy under this directory.")

(defconst package-get-2-download-sites-experimental-packages-regex
"[^/]+/experimental/packages$"
"Regular expression matching package pre-release path.")

; Missing from package-get.el:
; ftp://ftp.planetmirror.com/pub/xemacs/beta/experimental/packages/
; ** Ping ** ping ** ftp.au.xemacs.org
; Pinging www.planetmirror.com [203.16.234.20] with 32 bytes of data:
; ** Ping ** ping ** ftp.planetmirror.com
; Pinging ftp.planetmirror.com [203.16.234.86] with 32 bytes of data:

; 2007-08-18
; /beta/experimental/packages Exceptions (only /xemacs-21.5/experimental/packages available!):
; ftp://ftp.br.xemacs.org/pub/xemacs/xemacs-21.5/experimental/packages
; ftp://ftp.cz.xemacs.org/MIRRORS/ftp.xemacs.org/pub/xemacs/xemacs-21.5/experimental/packages

; HTTP path exceptions (see xemacsweb\Download\index.content):
(defun package-get-2-download-sites-map-ftp-to-http (host path)
  (cond
   ;; http path needs /ftp/ inserted between host name and ftp path
   ;; component
   ((string-match
     (regexp-opt
      '("ftp.be.xemacs.org"
        "ftp.ch.xemacs.org")
      'words) host)
    (concat host "/ftp/" path))
   ;; http path needs initial substring removed from ftp path
   ;; (multiple variants)
   ((string-match "ftp\\.gr\\.xemacs\\.org" host)
    (concat host "/"
            (substring path (length "mirrors/XEmacs/"))))
   ((string-match "ftp\\.ru\\.xemacs\\.org" host)
    (concat host "/"
            (substring path (length "pub/emacs/xemacs/"))))
   ((string-match "ftp\\.sa\\.xemacs\\.org" host)
    (concat host "/"
            (substring path (length "pub/xemacs.org/"))))
   ((string-match "ftp\\.it\\.xemacs\\.org" host)
    (concat host "/"
            (substring path (length "unix/packages/XEMACS/"))))
   ((string-match "ftp\\.pt\\.xemacs\\.org" host)
    (concat host "/"
            (substring path (length "pub/MIRRORS/ftp.xemacs.org/"))))
   ((string-match "ftp\\.hk\\.xemacs\\.org" host)
    (concat "xemacsftp.hkmirror.org/"
            (substring path (length "pub/xemacsftp/"))))
   ;; http path needs component stripped out of ftp path
   ((string-match "ftp\\.nl\\.xemacs\\.org" host)
    (concat host "/" (replace-in-string path "/ftp/" "/")))
   ;; http path is same as ftp path
   (t
    (concat host "/" path))))

(defun package-get-2-download-sites-file (file site-list teaser)
  (with-temp-file
      (expand-file-name file package-get-2-download-sites-output-root-directory)
    ;; Automatically buffer-local when set in any fashion:
    (setq buffer-file-coding-system 'no-conversion-unix)
    (insert
     (package-get-2-download-sites-generated-by-string))
    (insert teaser)
    (insert "  <ul>\n")
    (mapc
     (lambda (e)
       (if (string-match
            package-get-2-download-sites-ftp-only-regexp
            (second e))
           (insert
            (format "    <li><a href=\"ftp://%s/%s\">%s</a></li>\n"
                    (second e) (third e) (first e)))
         (insert
          (format "    <li><a href=\"http://%s\">%s</a></li>\n"
                  (package-get-2-download-sites-map-ftp-to-http (second e) (third e))
                  (first e)))))
     site-list)
    (insert "  </ul>\n")))

(defun package-get-2-download-sites-pre-release ()
  package-get-pre-release-download-sites)

(defun package-get-2-download-sites-beta ()
  (mapcar
   (lambda (e)
     (list (replace-in-string (first e) " Pre-Releases" "")
           (second e)
           (replace-in-string (third e) "/experimental/packages$" "")))
   package-get-pre-release-download-sites))

(defun package-get-2-download-sites-packages ()
  package-get-download-sites)

(defun package-get-2-download-sites-stable ()
  (mapcar
   (lambda (e)
     (list (replace-in-string (first e) " Pre-Releases" "")
           (second e)
           (replace-in-string (third e) "/packages$" "/stable")))
   package-get-download-sites))

; (defun package-get-2-download-sites-netinstall ()
;   (mapcar
;    (lambda (e)
;      (list (replace-in-string (first e) " Pre-Releases" "")
;            (second e)
;            (replace-in-string
;             (third e)
;             package-get-2-download-sites-experimental-packages-regex
;             "binaries/win32/netinstall/xemacs-i586-pc-win32-21.4.13.tar.gz")))
;    package-get-pre-release-download-sites))

; (defun package-get-2-download-sites-installshield ()
;   (mapcar
;    (lambda (e)
;      (list (replace-in-string (first e) " Pre-Releases" "")
;            (second e)
;            (replace-in-string
;             (third e)
;             package-get-2-download-sites-experimental-packages-regex
;             "binaries/win32/installshield/xemacs-21.5.17.exe")))
;    package-get-pre-release-download-sites))

(defun package-get-2-download-sites-innosetup (kit)
  (mapcar
   (lambda (e)
     (list (replace-in-string (first e) " Pre-Releases" "")
           (second e)
           (replace-in-string
            (third e)
            package-get-2-download-sites-experimental-packages-regex
            (concat "binaries/win32/InnoSetup/" kit))))
   package-get-pre-release-download-sites))

; package-get-2-download-sites-gamma

(defun package-get-2-download-sites ()
  "Generate files under
  `package-get-2-download-sites-output-root-directory' based on current
  values of `package-get-download-sites' and
  `package-get-pre-release-download-sites'."
  (interactive)
  (package-get-2-download-sites-file
   "Releases/core-stable.txt"
   (package-get-2-download-sites-stable)
   "
  <a id=\"Stable-Download\" name=\"Stable-Download\">Download</a> a stable release from
  <a href=\"http://ftp.xemacs.org/xemacs/stable/\">ftp.xemacs.org</a>
  or a mirror in your country:

  <p><a href=\"#index\">Goto</a> Index</p>

")
  (package-get-2-download-sites-file
   "Releases/core-beta.txt"
   (package-get-2-download-sites-beta)
   "
  <a id=\"Beta-Download\" name=\"Beta-Download\">Download</a> a beta release from
  <a href=\"http://ftp.xemacs.org/xemacs/beta/\">ftp.xemacs.org</a>
  or a mirror in your country:

  <p><a href=\"#index\">Goto</a> Index</p>

")
  (package-get-2-download-sites-file
   "Releases/packages-official.txt"
   (package-get-2-download-sites-packages)
   "
  <p>
  <a id=\"Packages-Download\" name=\"Packages-Download\">Download</a> XEmacs Packages inside XEmacs using the Tools->Packages
  menu, from
  <a href=\"http://ftp.xemacs.org/xemacs/packages/\">ftp.xemacs.org</a>,
  or from a mirror in your country:
  </p>

  <p><a href=\"#index\">Goto</a> Index</p>

")
  (package-get-2-download-sites-file
   "Releases/packages-pre-release.txt"
   (package-get-2-download-sites-pre-release)
   "
  <p>
  <a id=\"Pre-Releases-Download\" name=\"Pre-Releases-Download\">Download</a> XEmacs Pre-Release Packages inside XEmacs using the
  Tools->Packages menu, from <a
  href=\"http://ftp.xemacs.org/xemacs/beta/experimental/packages/\">ftp.xemacs.org</a>,
  or from a mirror in your country:
  </p>

  <p><a href=\"#index\">Goto</a> Index</p>

")
;   (package-get-2-download-sites-file
;    "Download/win32/netinstall-win32.txt"
;    (package-get-2-download-sites-netinstall)
;    "
;   <a id=\"Netinstall-Download\" name=\"Netinstall-Download\">Download</a>
;   an outdated Windows installkit from <a
;   href=\"http://ftp.xemacs.org/xemacs/binaries/win32/netinstall/\">ftp.xemacs.org</a>
;   or a mirror in your country, if you need to use a release not
;   available in form of the recommended <a
;   href=\"#InnoSetup-Download\">InnoSetup</a> install kit for some
;   reason:

;   <p><a href=\"#index\">Goto</a> Index</p>
; ")
;   (package-get-2-download-sites-file
;    "Download/win32/installshield-win32.txt"
;    (package-get-2-download-sites-installshield)
;    "  <a id=\"InstallShield-Download\"
;   name=\"InstallShield-Download\">Download</a> an outdated Windows
;   installkit from <a
;   href=\"http://ftp.xemacs.org/xemacs/binaries/win32/installshield/\">ftp.xemacs.org</a>
;   or a mirror in your country, if you don't want to use the if you
;   need to use a release not available in form of the recommended <a
;   href=\"#InnoSetup-Download\">InnoSetup</a> install kit for some
;   reason:

;   <p><a href=\"#index\">Goto</a> Index</p>

; ")
  (package-get-2-download-sites-file
   "Download/win32/innosetup-stable-win32.txt"
   (package-get-2-download-sites-innosetup "XEmacs_Setup_21.4.21.exe")
   "
  <a id=\"InnoSetup-Stable-Download\" name=\"InnoSetup-Stable-Download\">Download</a>
  the recommended stable native Windows installkit from <a
  href=\"http://ftp.xemacs.org/xemacs/binaries/win32/InnoSetup/\">ftp.xemacs.org</a>
  or a mirror in your country:

  <p><a href=\"#index\">Goto</a> Index</p>

")
  (package-get-2-download-sites-file
   "Download/win32/innosetup-beta-win32.txt"
   (package-get-2-download-sites-innosetup "XEmacs_Setup_21.5-b28-2007-09-26.exe")
   "
  <a id=\"InnoSetup-Beta-Download\" name=\"InnoSetup-Beta-Download\">Download</a>
  the recommended beta native Windows installkit from <a
  href=\"http://ftp.xemacs.org/xemacs/binaries/win32/InnoSetup/\">ftp.xemacs.org</a>
  or a mirror in your country:

  <p><a href=\"#index\">Goto</a> Index</p>

")
  (package-get-2-download-sites-file
   "Download/win32/innosetup-gnuclient-win32.txt"
   (package-get-2-download-sites-innosetup "gnuclient_setup.exe")
   "
  <a id=\"InnoSetup-Gnuclient-Download\" name=\"InnoSetup-Gnuclient-Download\">Download</a>
  the recommended gnuclient Windows installkit from <a
  href=\"http://ftp.xemacs.org/xemacs/binaries/win32/InnoSetup/\">ftp.xemacs.org</a>
  or a mirror in your country:

  <p><a href=\"#index\">Goto</a> Index</p>

"))

(defun package-get-2-download-sites-generated-by-string ()
  (format
   "  <!-- Generated by %s
       at %s %+.4d (%s)
       by M-x package-get-2-download-sites
       available from XEmacs CVS at xemacs-builds/adrian/website -->\n"
   emacs-version
   (current-time-string)
   (/
    (nth 0
         (current-time-zone))
    36)
   (nth 1
        (current-time-zone))))
