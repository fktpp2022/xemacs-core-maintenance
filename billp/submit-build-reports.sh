#!/bin/sh

PLATFORM=$1
XEMACS_SRC=$2
LOGFILE="$PLATFORM-log"
XEMACSEN=`find $PLATFORM -name xemacs`
SUCCESSFUL_RUNS=""
FAILURE_RUNS=""

# Check whether they are runnable at all first...
for x in $XEMACSEN
do
  $x -q -eval '(progn (sleep-for 1.5) (kill-emacs 79))'
  if [ $? = 79 ]; then
      SUCCESSFUL_RUNS="$SUCCESSFUL_RUNS $x"
      echo "Succesfully ran $x"
  else
      FAILURE_RUNS="$FAILURE_RUNS $x"
      echo "Failed to run $x"
  fi
done

for x in $SUCCESSFUL_RUNS
do
  XEMACS_SUCCESSP=SUCCESS $x -batch -l ${XEMACS_SRC}/auto-submit-build-report.el -f kill-emacs
done

for x in $FAILURE_RUNS
do
  XEMACS_SUCCESSP=FAILURE $x -batch -l ${XEMACS_SRC}/auto-submit.el -f kill-emacs
done
