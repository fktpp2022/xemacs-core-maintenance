#!/bin/sh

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


# The dir where we're doing the testing.  Will be created if it doesn't exist.
BUILD_DIR="/home/scop/xemacs-tests"

# Ditto for build logs.
LOG_DIR="$BUILD_DIR/logs"

# Compress logs?  Leave this empty if you don't want that.
COMPRESS="bzip2 -9f"

# The make command.  You will need GNU make (and GNU time(1) for the default).
MAKE="/usr/bin/time --verbose make"

# Top level build options, followed by targets.
TOPLEVEL_TARGETS="-k autoloads install"

# Per-package build options, followed by targets.
PACKAGE_TARGETS="autoloads install"

# The XEmacs executables with which the smoketests are run.
XEMACSEN="/usr/bin/xemacs \
          /usr/local/lib/xemacs-21.1.14/bin/xemacs \
          /usr/local/lib/xemacs-21.5.9/bin/xemacs"

# Global CVS options.
CVS_OPTS="-q -z3 -d:pserver:cvs@cvs.xemacs.org:2401/pack/xemacscvs"

# Options to "cvs checkout".
CHECKOUT_OPTS="-P"

# Options to "cvs update".
UPDATE_OPTS="-dAP"

# Keep logs from successful build phases?  Non-empty means yes.
KEEP_SUCCESSFUL_LOGS=

# Always checkout instead of updating and distcleaning?  Non-empty means yes.
ALWAYS_CHECKOUT=

# Check build output for possible argument count errors?  Non-empty means yes.
CHECK_ARGUMENTS=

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
    echo -n "texi2html: " ; texi2html -version 2>&1 | head -1
}

# -----------------------------------------------------------------------------

# Build all packages, run this from the packages/ dir.
buildAll ()
{
    XEMACS=$1

    echo "------ Packages build smoketest -- all from top level"
    getInfo $XEMACS
    echo "------ $MAKE $TOPLEVEL_TARGETS"
    $MAKE $TOPLEVEL_TARGETS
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
    [ -n "$1" ] && $MAKE -C $2 autoloads >/dev/null 2>&1
}

# -----------------------------------------------------------------------------

# Show result of a build.  Return 0 if all looks ok, 1 otherwise.
showResult ()
{
    RETVAL=$1
    LOGFILE=$2

    if [ "$RETVAL" = "0" ]; then
        # Catch "** function-name called with n arguments, but accepts only m"
        if [ -n "$CHECK_ARGUMENTS" ]; then
            if grep -q ' but accepts only ' "$LOGFILE"; then
                echo "    Warning: possible arg count error(s), see $LOGFILE"
                RETVAL=1
            fi
        fi
                
        if [ "$RETVAL" = "0" ]; then
            echo "    Looks good."
            RETVAL=0
        fi
    else
        echo "    Warning: possible error(s), see $LOGFILE"
        RETVAL=1
    fi

    return $RETVAL
}

# -----------------------------------------------------------------------------

DATE=`date +"%Y-%m-%d_%H-%M"`
echo "XEmacs packages smoketest started ($DATE)."

[ ! -d "$BUILD_DIR" ] && mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

if [ -n "$ALWAYS_CHECKOUT" -a -d packages ]; then
    echo "  Removing existing packages dir..."
    rm -rf packages
fi

if [ ! -d packages ]; then
    echo "  Checking out a fresh packages tree into $BUILD_DIR/packages..."
    cvs $CVS_OPTS checkout $CHECKOUT_OPTS packages
    cd packages
else
    cd packages
    cleanUp
    echo "  Updating packages tree in $BUILD_DIR/packages..."
    cvs $CVS_OPTS update $UPDATE_OPTS
fi

sed "s|^XEMACS *=.*\$|XEMACS ?= xemacs| ;
     s|^\(XEMACS_INSTALLED_PACKAGES_ROOT *=\).*\$|\1 $BUILD_DIR|" \
  < Local.rules.template > Local.rules

[ ! -d "$LOG_DIR/$DATE" ] && mkdir -p "$LOG_DIR/$DATE"

N=0
for XEMACS in $XEMACSEN; do

    N=`expr $N + 1`
    LOGFILE="$LOG_DIR/$DATE/build-all-$N.log"
    echo "  Building all packages from top level..."
    buildAll $XEMACS > $LOGFILE 2>&1
    showResult $? $LOGFILE
    RETVAL=$?
    if [ "$RETVAL" = "0" -a -z "$KEEP_SUCCESSFUL_LOGS" ]; then
        rm -f $LOGFILE
    else
        [ -n "$COMPRESS" ] && $COMPRESS $LOGFILE
    fi
    cleanUp 1 "."

    for PACKAGE in `ls -1 mule-packages | grep -v CVS | grep -v Makefile`; do
        [ ! -d "mule-packages/$PACKAGE" ] && continue
        LOGFILE="$LOG_DIR/$DATE/build-$PACKAGE-$N.log"

        echo "  Building package mule-packages/$PACKAGE..."
        cd "mule-packages/$PACKAGE"
        buildOne $XEMACS "mule-packages/$PACKAGE" > $LOGFILE 2>&1
        showResult $? $LOGFILE
        RETVAL=$?
        cleanUp 1 ".."
        cd ../..
        if [ "$RETVAL" = "0" -a -z "$KEEP_SUCCESSFUL_LOGS" ]; then
            rm -f $LOGFILE
        else
            [ -n "$COMPRESS" ] && $COMPRESS $LOGFILE
        fi
    done

    for PACKAGE in `ls -1 xemacs-packages | grep -v CVS | grep -v Makefile`; do
        [ ! -d "xemacs-packages/$PACKAGE" ] && continue
        LOGFILE="$LOG_DIR/$DATE/build-$PACKAGE-$N.log"

        echo "  Building package xemacs-packages/$PACKAGE"
        cd "xemacs-packages/$PACKAGE"
        buildOne $XEMACS "xemacs-packages/$PACKAGE" > $LOGFILE 2>&1
        showResult $? $LOGFILE
        RETVAL=$?
        cleanUp 1 ".."
        cd ../..
        if [ "$RETVAL" = "0" -a -z "$KEEP_SUCCESSFUL_LOGS" ]; then
            rm -f $LOGFILE
        else
            [ -n "$COMPRESS" ] && $COMPRESS $LOGFILE
        fi
    done

    cleanUp
done

echo "Done."

# -----------------------------------------------------------------------------
