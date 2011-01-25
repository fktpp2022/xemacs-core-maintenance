# This is a dictionary of files that is not easily converted from
# GPLv2 or later to GPLv3 or later because they are not GPLv2 or
# later. The reason we can live with that is given together with the
# file name.
#    Unfortunately some comments are more or less things left to do and
# might not be things we should live with in a GPLV3 or later XEmacs.

# Explanation...
GPLv3 = "GPLv3 or later -- But script can't identify it for some reason."
GPLv2_NoMetaData = "GPLv2 or later but there is not meta data for the file where this can be documented."
LISPREF_TEXI = "see lispref.texi for copyright, not version 2 or later!?"
MIT_NOA = 'MIT-style "no advertising" license'
MIT = "MIT"
NOEXP = "Emacs version has no explicit license declaration"
OFSF = "old FSF Documentation license"
TO_SHORT = "Too short. (< 10 lines)"

nonsense = { 
    "INSTALL" : OFSF,
    "aclocal.m4" : GPLv3,
    "config.guess" : "Part of config which is still GPLv2 or later. See \"http://savannah.gnu.org/projects/config\"",
    "config.sub" : "Part of config which is still GPLv2 or later. See \"http://savannah.gnu.org/projects/config\"",
    "etc/VEGETABLES"  : "Not copyrightable.",
    "etc/ctags.1"  : "Part of the etags distribution, which is not part of XEmacs.",
    "etc/etags.1" : "Part of the etags distribution, which is not part of XEmacs.",
    "etc/sample.Xdefaults" : "It is deprecated, so it can be removed but is only a three line reference to .Xresources",
    "etc/gnuattach.1" : "simple man link to gnuserv.1",
    "etc/gnuclient.1" : "simple man link to gnuserv.1",
    "etc/gnudoit.1" : "simple man link to gnuserv.1",
    "etc/refcard.ps.gz" : "Generated from refcard..tex",
    "etc/XKeysymDB" : MIT,
    "etc/ETAGS.ChangeLog" : "BSD and GPL v2 or later",
    "etc/custom/example-themes/ex-custom-file" : "Generated(!?) or GPL V2 or later?",
    "etc/xemacs-X.ico" : GPLv2_NoMetaData,
    "install-sh" : MIT_NOA,
    "info/dir" : "Generated(?)",
    "lib-src/b2m.c" : "This is the version from GNU Emacs, so should be OK.",
    "lib-src/config.values.in" : "Generated.",
    "lib-src/emacs.csh" : "I don't think this even works with XEmacs (\"emacsclient\"), so I believe we can just delete it.",
    "lib-src/insert-data-in-exec.c" : "Compatible license.",
    "lib-src/mmencode.c" : "Compatible license.",
    "modules/canna/install-sh" : MIT,
    "modules/ldap/install-sh" : MIT,
    "modules/postgresql/install-sh" : MIT,
    "modules/sample/external/install-sh" : MIT,
    "modules/sample/internal/install-sh" : MIT,
    "nt/Xmd.patch" : "GPLv2 or later but only a few lines",
    "nt/file.ico" : MIT,
    "nt/lisp.ico" : "Trivial modification of file.ico, likely MIT or GPLv2 or later too",
    "nt/paths.h" : "Generated",
    "nt/minitar.c" : "Public domain",
    "nt/xemacs.ico" : GPLv2_NoMetaData,
    "lisp/term/vt102.el" : NOEXP,
    "lisp/term/vt125.el" : NOEXP,
    "lisp/term/vt200.el" : NOEXP,
    "lisp/term/vt201.el" : NOEXP,
    "lisp/term/vt220.el" : NOEXP,
    "lisp/term/vt240.el" : NOEXP,
    "lisp/term/vt300.el" : NOEXP,
    "lisp/term/vt320.el" : NOEXP,
    "lisp/term/vt400.el" : NOEXP,
    "lisp/term/vt420.el" : NOEXP,
    "lisp/term/bobcat.el" : NOEXP,
    "lisp/dump-paths.el" : "Empty file. Not copyrightable.",
    "lock/.precious"  : "Not copyrightable.",
    "move-if-change" : "Identical to GPLv3 or later Emacs version",
    "src/alloca.c" : "Public domain.",
    "src/emacs-marshals.c" : "Generated.",
    "src/emacs-widget-accessors.c" : "Generated.",
    "src/intl-auto-encap-win32.c" : "Generated",
    "src/intl-auto-encap-win32.h" : "Generated",
    "src/libsst.c" : "Compatible license.",
    "src/libsst.h" : "Compatible license.",
    "src/libst.h" : "Compatible copyright.",
    "src/linuxplay.c" : "Compatible license. (MIT-like)",
    "src/miscplay.c" : "Compatible license. (MIT-like)",
    "src/miscplay.h" : "Compatible license. (MIT-like)",
    "src/nas.c" : "Compatible license. (MIT-like)",
    "src/paths.h.in" : "Generated.",
    "src/s/openbsd.h"  : TO_SHORT,
    "src/s/usg5-4-2.h" : TO_SHORT,
    "src/s/irix6-0.h" : "Can probably be removed since irix is discontinued although still supported by SGI a few more years!?",
    "src/sunplay.c" : "Compatible copyright.",
    "src/depend" : "Generated",
    "tests/tooltalk/beeps.el" : TO_SHORT,
    "tests/gtk/UNIMPLEMENTED" : "Does notes need a license?",
    "etc/gtkrc" : "Permission to go GPLv3 or later given by author Malcolm Purvis",
    "version.sh.in" : TO_SHORT,
    "lib-src/README" : TO_SHORT,
    "nt/Installation.el" : TO_SHORT,
    "etc/package-index.LATEST.gpg" : "Generated",
    "etc/InstallGuide" : "Humor!? According to the file included by permission of the author!?",
    "lisp/mule/mule-locale.txt" : "Only commited by Ben -> GPLv2?",
    "modules/common/configure-post.ac" : GPLv3,
    "modules/common/configure-pre.ac" : GPLv3,
    "CHANGES-beta" : "Steven Turnbull fixes this when doing the release",
    "nt/xemacs.dsw" : "Standard generated workspace file. Not copyrightable!?",
} 
