#!/bin/bash
#Author: Carlos Andres Ortiz Mahecha
#Use before configuring pipeline again or making it a git operation


rm -f paths.log
rm -f pro_paths.log
cd test/
rm -f conf.sh
rm -f paths.log
rm -f *.out
rm -rf workdir_test
cd ../BindingInteraction/
# init.sh copies these scripts to the root. Older versions moved them: then it is moved back.
for script in clean.sh conf.sh paths.sh pro_paths.sh setup.sh install.sh pre-run.sh uninstall.sh
do
  if [ -f $script ]; then
    rm -f ../$script
  elif [ -f ../$script ]; then
    mv ../$script .
    chmod -x $script
  fi
done

echo "****** MHCBI says: ******"
echo "  The pipeline has been cleaned"
echo "  The pipeline is ready to configure or git (add, commit, pull, push...)"
