# This is a dictionary of files that does not easilly convertt from
# GPLv2 or later to GPLv3 or later because they are not GPLv2 or
# later. The reason we can live with that is given together with the
# file name.

# Explanation...
GPLv3 = "GPLv3 or later -- But script can't identify it for some reason."
LISPREF_TEXI = "see lispref.texi for copyright, not version 2 or later!?"
MIT_NOA = 'MIT-style "no advertising" license'
NL = "No license"
NOEXP = "Emacs version has no explicit license declaration"
OFSF = "old FSF Documentation license"

nonsense = { 
    "CHANGES-beta" : "No copyright",
    "INSTALL" : OFSF,
    "PROBLEMS": "No copyright",
    "aclocal.m4" : GPLv3,
    "config.guess" : "Part of config which is still GPLv2 or later. See \"http://savannah.gnu.org/projects/config\"",
    "config.sub" : "Part of config which is still GPLv2 or later. See \"http://savannah.gnu.org/projects/config\"",
    "etc/VEGETABLES"  : "Not copyrightable.",
    "etc/ctags.1"  : "Part of the etags distribution, which is not part of XEmacs.",
    "etc/etags.1" : "Part of the etags distribution, which is not part of XEmacs.",
    "etc/sample.Xdefaults" : "I think we can remove this one now, even if people use .Xdefaults personally it's been 10 years or more since it was deprecated by the X11 developers.",
    "install-sh" : MIT_NOA,
    "lib-src/b2m.c" : "This is the version from GNU Emacs, so should be OK.",
    "lib-src/config.values.in" : "Generated.",
    "lib-src/emacs.csh" : "I don't think this even works with XEmacs (\"emacsclient\"), so I believe we can just delete it.",
    "lib-src/insert-data-in-exec.c" : "Compatible license.",
    "lib-src/mmencode.c" : "Compatible license.",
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
    "lock/.precious"  : "Not copyrightable.",
    "move-if-change" : "Identical to GPLv3 or later Emacs version",
    "src/alloca.c" : "Public domain.",
    "src/emacs-marshals.c" : "Generated.",
    "src/emacs-widget-accessors.c" : "Generated.",
    "src/intl-auto-encap-win32.c" : "Generated",
    "src/intl-auto-encap-win32.c" : "Generated.",
    "src/intl-auto-encap-win32.h" : "Generated",
    "src/intl-auto-encap-win32.h" : "Generated.",
    "src/libsst.c" : "Compatible license.",
    "src/libsst.h" : "Compatible license.",
    "src/libst.h" : "Compatible copyright.",
    "src/linuxplay.c" : "Compatible copyright.",
    "src/miscplay.c" : "Copyright is compatible with GPLv3.",
    "src/miscplay.h" : "Compatible copyright.",
    "src/nas.c" : "Compatible license.",
    "src/paths.h.in" : "Generated.",
    "src/s/openbsd.h"  : "Too short to need copyrighting. (< 10 lines)",
    "src/s/usg5-4-2.h" : "Too short to need copyrighting. (< 10 lines)",
    "src/sunplay.c" : "Compatible copyright.",
    "tests/tooltalk/beeps.el" : "Too short to need copyrighting. (< 10 lines)",
} 
