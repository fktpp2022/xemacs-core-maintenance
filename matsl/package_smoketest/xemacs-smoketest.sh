#!/bin/sh

#### Note: This the packages-smoketest.sh modified for the package
#### smoketest.

## packages-smoketest.sh -- Script for smoketesting XEmacs package builds.

## $Id$

## Copyright (C) 2002 Ville Skyttä.

## This file is part of XEmacs

## XEmacs is free software; you can redistribute it and/or modify
## it under the terms of the GNU General Public License as published by
## the Free Software Foundation; either version 2 of the License, or
## (at your option) any later version.

## XEmacs is distributed in the hope that it will be useful,
## but WITHOUT ANY WARRANTY; without even the implied warranty of
## MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
## GNU General Public License for more details.

## You should have received a copy of the GNU General Public License
## along with this program; if not, write to the Free Software
## Foundation, Inc., 59 Temple Place, Suite 330, Boston, MA  02111-1307 USA

## TODO: build only if no changes in CVS since last build

######## W a r n i n g ! ########

## This script will possibly delete files and directories in BUILD_DIR, make
## sure you're using a dir dedicated to this script there.

# Setup PATHs for build
export TEXMF=/home/matsl/work/smoketest/share/texmf
PATH=$HOME/work/smoketest/bin:$HOME/work/smoketest/bin/i686-pc-linux-gnu:$PATH:/usr/X11R6/bin
export PATH

# The dir where we're doing the testing.  Will be created if it doesn't exist.
BUILD_DIR="$HOME/work/smoketest/build"

# Ditto for build logs.
LOG_DIR="$BUILD_DIR/logs"

# Compress logs?  Leave this empty if you don't want that.
# COMPRESS="bzip2 -9f"
COMPRESS=

# The make executable.  You will need GNU make.
MAKE="make"

# The XEmacs executables with which the smoketests are run.
XEMACSEN="$HOME/work/smoketest/bin/xemacs-21.4.15 $HOME/work/smoketest/bin/xemacs-21.5-b17 $HOME/work/smoketest/bin/xemacs-21.1.14 $HOME/work/smoketest/nomule/bin/xemacs-21.4.15 $HOME/work/smoketest/nomule/bin/xemacs-21.5-b17 $HOME/work/smoketest/nomule/bin/xemacs-21.1.14"

# Global CVS options.
# CVS_OPTS="-q -z3 -d:pserver:cvs@cvs.xemacs.org:2401/pack/xemacscvs"

# Options to "cvs checkout".
CHECKOUT_OPTS="-P"

# Options to "cvs update".
UPDATE_OPTS="-dAP"

# Top level build targets.
TOPLEVEL_TARGETS="autoloads all install"

# Per-package build targets.
PACKAGE_TARGETS="$TOPLEVEL_TARGETS"

# Keep logs from successful build phases?  Non-empty means yes.
KEEP_SUCCESSFUL_LOGS=t

# Always checkout instead of updating and distcleaning?  Non-empty means yes.
ALWAYS_CHECKOUT=

# -----------------------------------------------------------------------------

# Output info about the system running the build.
getInfo ()
{
    XEMACS=$1
    $XEMACS -vanilla -version
    uname -a
    makeinfo --version | head -1
    tex --version | head -1
    dvips --version | head -1
    # msgfmt (from GNU gettext) is required to build liece
    msgfmt --version | head -1
}

# -----------------------------------------------------------------------------

# Build all packages, run this from the packages/ dir.
buildAll ()
{
    XEMACS=$1
    XEMACS_21_5=$2
    BUILD_WITHOUT_MULE=$3

    if [ "$XEMACS_21_5" = "NO" ]
    then
	XEMACS_21_5=
    fi

    if [ "$BUILD_WITHOUT_MULE" = "NO" ]
    then
	BUILD_WITHOUT_MULE=
    fi

    echo "------ Packages build smoketest -- all from top level"
    getInfo $XEMACS
    echo "------ $MAKE $TOPLEVEL_TARGETS"
    $MAKE XEMACS=$XEMACS XEMACS_21_5=$XEMACS_21_5 BUILD_WITHOUT_MULE=$BUILD_WITHOUT_MULE $TOPLEVEL_TARGETS
    RETVAL=$?
    echo "------ End of build -- all from top level"
    return $RETVAL
}

# -----------------------------------------------------------------------------

# Build a single package, run this in a package dir, eg.
# packages/xemacs-packages/prog-modes.
buildOne ()
{
    XEMACS=$1
    PACKAGE=$2

    echo "------ Packages build smoketest -- $PACKAGE"
    getInfo $XEMACS
    echo "------ $MAKE $PACKAGE_TARGETS"
    $MAKE $PACKAGE_TARGETS
    RETVAL=$?
    echo "------ End of build -- $PACKAGE"
    return $RETVAL
}

# -----------------------------------------------------------------------------

# Clean up, prepare for next test.
cleanUp ()
{
    echo "    Cleaning up..."
    $MAKE distclean >/dev/null 2>&1
    # [ -n "$1" ] && $MAKE -C $2 autoloads >/dev/null 2>&1
}

# -----------------------------------------------------------------------------

# Show result of a build.
showResult ()
{
    if [ "$1" = "0" ]; then
        echo "    Looks good."
    else
        echo "    Warning: possible error(s), see $2 for details."
    fi
}

# -----------------------------------------------------------------------------

DATE=`date +"%Y-%m-%d_%H-%M"`
echo "XEmacs packages smoketest started ($DATE)."

cd $BUILD_DIR/packages
cleanUp
# echo "  Updating packages tree in $BUILD_DIR/packages..."
# cvs $CVS_OPTS update $UPDATE_OPTS

# sed 's/^XEMACS *=.*$/XEMACS ?= xemacs/' < Local.rules.template > Local.rules

# [ ! -d "$LOG_DIR/$DATE" ] && mkdir -p "$LOG_DIR/$DATE"

N=0
for XEMACS in $XEMACSEN; do

    N=`expr $N + 1`

    # Is this a 21.5 version?
    if echo $XEMACS | grep 21\.5
    then
	XEMACS_21_5=NO
    else
	XEMACS_21_5=NO
    fi

    # Build with mule or not?
    if echo $XEMACS | grep '/nomule/'
    then
	BUILD_WITHOUT_MULE=t
    else
	BUILD_WITHOUT_MULE=NO
    fi

    LOGFILE="$LOG_DIR/${DATE}_build-all-$N.log"
    echo "  Building all packages from top level..."
    echo "  Like this: buildAll $XEMACS $XEMACS_21_5 $BUILD_WITHOUT_MULE"
    time buildAll $XEMACS $XEMACS_21_5 $BUILD_WITHOUT_MULE > $LOGFILE 2>&1
    RETVAL=$?
    echo "Status = $RETVAL" >> $LOGFILE
    tail -256 $LOGFILE > "$LOGFILE.tail"

    # Check macros
    find . -type f -name \*.el | xargs awk -f gen-macro-list.awk > macro.list
    awk -f find-macro-err.awk < $LOGFILE > $LOG_DIR/${DATE}_macro_err_$N.txt

    showResult $RETVAL $LOGFILE
    if [ "$RETVAL" = "0" -a -z "$KEEP_SUCCESSFUL_LOGS" ]; then
        rm -f $LOGFILE
    else
        [ -n "$COMPRESS" ] && $COMPRESS $LOGFILE
    fi
#    cleanUp 1 "."


    # Save sumo-package
    (cd ..; tar -zcf logs/xemacs-sumo-${DATE}-$N.tgz xemacs-packages mule-packages)

    # Remove installed packages
    rm -rf ../xemacs-packages ../mule-packages

#      for PACKAGE in `ls -1 mule-packages | grep -v CVS | grep -v Makefile`; do
#          [ ! -d "mule-packages/$PACKAGE" ] && continue
#          LOGFILE="$LOG_DIR/$DATE/build-$PACKAGE-$N.log"

#          echo "  Building package mule-packages/$PACKAGE..."
#          cd "mule-packages/$PACKAGE"
#          time buildOne $XEMACS "mule-packages/$PACKAGE" > $LOGFILE 2>&1
#          RETVAL=$?
#          showResult $RETVAL $LOGFILE
#          cleanUp 1 ".."
#          cd ../..
#          if [ "$RETVAL" = "0" -a -z "$KEEP_SUCCESSFUL_LOGS" ]; then
#              rm -f $LOGFILE
#          else
#              [ -n "$COMPRESS" ] && $COMPRESS $LOGFILE
#          fi
#      done

#      for PACKAGE in `ls -1 xemacs-packages | grep -v CVS | grep -v Makefile`; do
#          [ ! -d "xemacs-packages/$PACKAGE" ] && continue
#          LOGFILE="$LOG_DIR/$DATE/build-$PACKAGE-$N.log"

#          echo "  Building package xemacs-packages/$PACKAGE"
#          cd "xemacs-packages/$PACKAGE"
#          time buildOne $XEMACS "xemacs-packages/$PACKAGE" > $LOGFILE 2>&1
#          RETVAL=$?
#          showResult $RETVAL $LOGFILE
#          cleanUp 1 ".."
#          cd ../..
#          if [ "$RETVAL" = "0" -a -z "$KEEP_SUCCESSFUL_LOGS" ]; then
#              rm -f $LOGFILE
#          else
#              [ -n "$COMPRESS" ] && $COMPRESS $LOGFILE
#          fi
#      done

    cleanUp
done

echo "Done."

# -----------------------------------------------------------------------------
