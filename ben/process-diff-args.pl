: #-*- Perl -*-

### cvs-diff --- front end to `cvs diff'

## Copyright (C) 2001 Ben Wing.

## Author: Ben Wing <ben@xemacs.org>
## Maintainer: Ben Wing <ben@xemacs.org>
## Current Version: 1.1, April 6, 2001

## This file is part of XEmacs.

## XEmacs is free software; you can redistribute it and/or modify it
## under the terms of the GNU General Public License as published by
## the Free Software Foundation; either version 2, or (at your option)
## any later version.

## XEmacs is distributed in the hope that it will be useful, but
## WITHOUT ANY WARRANTY; without even the implied warranty of
## MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
## General Public License for more details.

## You should have received a copy of the GNU General Public License
## along with XEmacs; see the file COPYING.  If not, write to the Free
## Software Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA
## 02111-1307, USA.

eval 'exec perl -w -S $0 ${1+"$@"}' # Portability kludge
    if 0;

use strict;
use Getopt::Long;

# Extract out our own and all diff options so that we can reliably get
# the actual files to `cvs diff'.

sub GetDiffOptions {
  my $options_hash = shift;
  my @our_options = @_;

  $Getopt::Long::ignorecase = 0;
  &GetOptions (
	       $options_hash,
	       # our own options
	       @our_options,
	       # diff options
	       'l', 'R', 'D=s', 'N', 'r=s', 'ifdef=s',
	       'i', 'ignore-case',
	       'w', 'ignore-all-space',
	       'b', 'ignore-space-change',
	       'B', 'ignore-blank-lines',
	       'I=s', 'ignore-matching-lines=s',
	       'binary',
	       'a', 'text',
	       'c', 'C=i', 'context:i',
	       'u', 'U=i', 'unified:i',
	       '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
	       'L=s', 'label=s',
	       'p', 'show-c-function',
	       'F=s', 'show-function-line=s',
	       'q', 'brief',
	       'e', 'ed',
	       'n', 'rcs',
	       'y', 'side-by-side',
	       'W:i', 'width=i',
	       'left-column',
	       'suppress-common-lines',
	       # 'DNAME', 'ifdef=s', overridden by CVS
	       'old-group-format=s',
	       'new-group-format=s',
	       'unchanged-group-format=s',
	       'changed-group-format=s',
	       'line-format=s',
	       'old-line-format=s',
	       'new-line-format=s',
	       'unchanged-line-format=s',
	       # 'l', overridden by CVS
	       'paginate',
	       't', 'expand-tabs',
	       'T', 'initial-tab',
	       # 'r', overridden by CVS
	       'recursive',
	       # 'N', overridden by CVS
	       'new-file',
	       'P', 'unidirectional-new-file',
	       's', 'report-identical-files',
	       'x=s', 'exclude=s',
	       'X=s', 'exclude-from=s',
	       'S=s', 'starting-file=s',
	       'horizon-lines=i',
	       'd', 'minimal',
	       'H', 'speed-large-files',
	       'v', 'version',
	       'help',
	      );
}

1;
