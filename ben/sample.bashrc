##### Sample .bashrc for Ben's XEmacs build/code environment -*- Shell-script -*-

##### Copyright (C) 2000-2004 Ben Wing.

##### This is an example of how to set up your XEmacs build/code
##### environment using Ben Wing's system.

# Specify the directory containing the XEmacs build/code environment
# scripts.  Everything else will be located from the configuration file
# (config-inc) within that directory.

xbin=/xemacs/xemacs-builds/ben

# Set up your path to contain the scripts in that directory.

export CVS_RSH=ssh
if [ -z "$PATHSET" ] ; then
  export PATH="`echo $HOME/bin:$xbin:$PATH:.`"
  export PATHSET=yes
fi

# Load the bash/zsh functions from that directory.

. $xbin/bash-functions

# Specify where the package source is, for use with the xps() function.
# Note that $x refers to the top-level directory containing all your
# workspaces (e.g. /src/xemacs or ~/xemacs).
xps="$x/package-src"

# Create aliases for your workspaces.  This gives you quick access to the
# various directories in each workspace, as well as the directories
# containing built configurations.

make-ws-aliases x   lilfix
make-ws-aliases x2  lilfix2
make-ws-aliases x3  lilfix3
make-ws-aliases b   build
make-ws-aliases l   latest
make-ws-aliases st  latest-stable
make-ws-aliases f   fixup
make-ws-aliases w   working
make-ws-aliases r   regex
make-ws-aliases g   glyph
make-ws-aliases ssc splash-screen-change
make-ws-aliases 8   8bit-mule

# Set up some aliases for various versions of GNU Emacs.

make-emacs-aliases en /src/emacs/emacs-21.2
make-emacs-aliases en1 /src/emacs/emacs-21.1
make-emacs-aliases e07 /src/emacs/emacs-20.7
make-emacs-aliases e06 /src/emacs/emacs-20.6
make-emacs-aliases e05 /src/emacs/emacs-20.5
make-emacs-aliases e03 /src/emacs/emacs-20.3
make-emacs-aliases e94 /src/emacs/emacs-19.34

# Make additional aliases for individual directories.  This assigns a shell
# variable of the specified name to the specified directory, and creates a
# shell alias of that name to change to the directory.

make-dir-alias op "$x/out-patches"
make-dir-alias ip "$x/in-patches"
make-dir-alias vci '/Program Files/Microsoft Visual Studio/VC98/Include'
make-dir-alias ww "/src/xemacsweb"

# Make some aliases for places in the package src.

make-dir-alias xpp "$xps/xemacs-packages"
make-dir-alias xpm "$xps/mule-packages"
make-dir-alias xpb "$xpp/xemacs-base"
make-dir-alias xpd "$xpp/xemacs-devel"
make-dir-alias xpe "$xpp/edit-utils"

# A convenient additional alias.

alias cdm='cd mule'
