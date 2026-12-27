#
# GUI for Dowser
#

package provide dowser_gui 1.1

namespace eval ::Dowser::GUI:: {

  package require dowser 1.0

  proc resetGUI { } {

    variable workDir [pwd]
    variable inputPSF {}
    variable inputPDB {}
    variable naType "auto"
    variable naTerm "auto"
    variable processedFile "processed-for-dowser.pdb"
    variable processSelection {all}
    variable forceKeepWaters 0
    variable deleteProcFiles 1

    variable dowserWatFile "placed-waters.pdb"
    variable dowserLogFile "dowser.log"

    # command-line options to dowser
    variable dowserHetero 0
    variable dowserProbe "0.2"
    variable dowserSeparation "1.0"
    variable dowserXtalWater "default"
    variable dowserTypeFile {}
    variable dowserParmFile {}

    # for combining waters
    variable selectcolor lightsteelblue; # Background color selected listbox elements 
    variable combinedPrefix {combined}
    variable waterFilesCount 0

  }
  resetGUI

}

proc dowser_guii { } { return [eval ::Dowser::GUI::dowser_gui] }

proc ::Dowser::GUI::dowser_gui { } {

  variable processedFile
  variable forceKeepWaters
  variable currentMol
  set currentMol [molinfo top]
  variable usableMolLoaded 1

   # "Force dowser to keep all water molecules present"
   set forceKeepWaters 1

      ::Dowser::GUI::processInputFile 

}

proc dowser_dow { } { return [eval ::Dowser::GUI::dowser_gui_dow] }

proc ::Dowser::GUI::dowser_gui_dow { } {

  variable processedFile
  variable forceKeepWaters
  variable currentMol
  set currentMol [molinfo top]
  variable usableMolLoaded 1
   # "Force dowser to keep all water molecules present"
   set forceKeepWaters 1

     ::Dowser::GUI::rundowser_from_gui dowser

}

proc dowser_dowr { } { return [eval ::Dowser::GUI::dowser_gui_dowr] }

proc ::Dowser::GUI::dowser_gui_dowr { } {

  variable processedFile
  variable forceKeepWaters
  variable currentMol
  set currentMol [molinfo top]
  variable usableMolLoaded 1
   # "Force dowser to keep all water molecules present"
   set forceKeepWaters 1

      ::Dowser::GUI::rundowser_from_gui dowser-repeat

}

proc dowser_dowx { } { return [eval ::Dowser::GUI::dowser_gui_dowx] }

proc ::Dowser::GUI::dowser_gui_dowx { } {

  variable processedFile
  variable forceKeepWaters
  variable currentMol
  set currentMol [molinfo top]
  variable usableMolLoaded 1
   # "Force dowser to keep all water molecules present"
   set forceKeepWaters 1

      ::Dowser::GUI::rundowser_from_gui dowserx

}

proc ::Dowser::GUI::getworkdir { } {

  variable workDir

  set newdir [tk_chooseDirectory \
    -title "Choose working directory" \
    -initialdir $workDir -mustexist true]

  if {[string length $newdir] > 0} {
    set workDir $newdir 
  } 
}

proc ::Dowser::GUI::changeDowserOptions { } {

  variable dowserTypeFile
  variable dowserParmFile
  variable dowserHetero 0
  variable dowserProbe "0.2"
  variable dowserSeparation "1.0"
  variable dowserXtalWater "default"
  variable ws

  # If already initialized, just turn on
  if { [winfo exists .dowserset] } {
    wm deiconify $ws
    return
  }
  set ws [toplevel ".dowserset"]
  wm title $ws "Dowser Options"
  wm resizable $ws 0 0

  set f [frame $ws.desc]
  label $f.desclabel  -text "These are command-line options passed directly to dowser.\nFor more information, please check dowser documentation."
  pack $f.desclabel
  pack $f -side top -padx 5 -pady 5 -expand 1 -fill x

  ############## frame for additional dictionary entries #################
  labelframe $ws.dict -bd 2 -relief ridge -text "Provide additional dowser dictionary files" -padx 1m -pady 1m
  
  set f [frame $ws.dict.files]
  set row 0

  grid [label $f.typefilelabel -text "Residue descriptions (type file):"] \
    -row $row -column 0 -columnspan 2 -sticky w
  incr row
  grid [entry $f.typefile -width 37 -textvariable ::Dowser::GUI::dowserTypeFile] \
    -row $row -column 0 -sticky ew
  grid [button $f.typefilebutton -text "Browse" \
    -command {
      set tempfile [tk_getOpenFile]
      if {![string equal $tempfile ""]} { set ::Dowser::GUI::dowserTypeFile $tempfile }
    }] -row $row -column 1 -sticky ew
  incr row

  grid [label $f.parmfilelabel -text "LJ parameters and MS radii (parm file):"] \
    -row $row -column 0 -columnspan 2 -sticky w
  incr row
  grid [entry $f.parmfilepsf -width 37 -textvariable ::Dowser::GUI::dowserParmFile] \
    -row $row -column 0 -sticky ew
  grid [button $f.parmfilebutton -text "Browse" \
    -command {
      set tempfile [tk_getOpenFile]
      if {![string equal $tempfile ""]} { set ::Dowser::GUI::dowserParmFile $tempfile }
    }] -row $row -column 1 -sticky ew
  incr row

  pack $f -side top -padx 0 -pady 5 -expand 1 -fill x

  pack $ws.dict -side top -padx 10 -pady 10 -expand 1 -fill x

  ############## frame for other options #################
  labelframe $ws.waters -bd 2 -relief ridge -text "Handling waters present in the initial structure" -padx 1m -pady 1m
  
  set f [frame $ws.waters.all]
  set row 0

  grid [radiobutton $f.noxtalwater -value "noxtalwater" -text "Do not test existing water positions (-noxtalwater)" \
    -variable [namespace current]::dowserXtalWater] \
    -row $row -column 0 -sticky w
  incr row
  grid [radiobutton $f.onlyxtalwater -value "onlyxtalwater" -text "Test only positions of existing waters (-onlyxtalwater)" \
    -variable [namespace current]::dowserXtalWater] \
    -row $row -column 0 -sticky w
  incr row
  grid [radiobutton $f.nonextalwater -value "default" -text "Default" \
    -variable [namespace current]::dowserXtalWater] \
    -row $row -column 0 -sticky w
  incr row

  pack $f -side top -padx 0 -pady 5 -expand 1 -fill x

  pack $ws.waters -side top -padx 10 -pady 10 -expand 1 -fill x

  ############## frame for other options #################
  labelframe $ws.options -bd 2 -relief ridge -text "Other options" -padx 1m -pady 1m
  
  set f [frame $ws.options.all]
  set row 0

  grid [checkbutton $f.hetero -text \
    "Include hetero atoms, except HOH residues (-hetero)" \
    -variable [namespace current]::dowserHetero] \
    -row $row -column 0 -columnspan 2 -sticky w -pady 5
  grid [button $f.heterohelp -padx 2 -pady 1 -text "?" \
    -command {tk_messageBox -type ok \
    -title "Dowser hetero option" -message "This option is uneffective with files processed by VMD, since VMD converts all HETATM entries to ATOM (thus ALL atoms are always included). If you do not want to include heteroatoms, remove them from the PDB before you start using the plugin."}] \
    -row $row -column 2 -sticky w 
  incr row

  grid [label $f.probelabel -text "Molecular surface probe size"] \
    -row $row -column 0 -sticky w
  grid [entry $f.probe -width 7 \
    -textvariable [namespace current]::dowserProbe] \
    -row $row -column 1 -sticky ew
  grid [label $f.probelabelcomment -text "(Angstrom)"] \
    -row $row -column 2 -sticky w
  incr row

  grid [label $f.seplabel -text "Separation between internal points"] \
    -row $row -column 0 -sticky w
  grid [entry $f.sep -width 7 \
    -textvariable [namespace current]::dowserSeparation] \
    -row $row -column 1 -sticky ew
  grid [label $f.seplabelcomment -text "(Angstrom)"] \
    -row $row -column 2 -sticky w
  incr row

  pack $f -side top -padx 0 -pady 5 -expand 1 -fill x

  pack $ws.options -side top -padx 10 -pady 10 -expand 1 -fill x

}

proc ::Dowser::GUI::processInputFile { } {

  variable workDir
  variable inputPSF
  variable inputPDB
  variable naType
  variable naTerm
  variable processedFile
  variable forceKeepWaters
  variable deleteProcFiles
  variable processSelection
  variable currentMol

  set outFiles(input_pdb) [file join $workDir "dowser_input_tmp.pdb"]
  set outFiles(convert_resnames) [file join $workDir "convert_resnames.pdb"]
  set outFiles(convert_na_resnames) [file join $workDir "convert_na_resnames.pdb"]
  set outFiles(convert_na_termini) [file join $workDir "convert_na_termini.pdb"]
  set outFiles(convert_names) [file join $workDir "convert_names.pdb"]
  set outFiles(convert_na_names) [file join $workDir "convert_na_names.pdb"]
  set outFiles(keep_waters) [file join $workDir "force_keep_waters.pdb"]
  set outFiles(convert_hoh_hetatm) [file join $workDir "convert_hoh_hetatm.pdb"]

  if { $currentMol == "none" } {
    tk_messageBox -type ok -message "Please load the molecule to be processed."
    return
  }
  set sel [atomselect $currentMol "$processSelection"]
  $sel writepdb $outFiles(input_pdb)
  $sel delete
  set inputPDB $outFiles(input_pdb)

  if { $inputPSF != {} } {
    ::Dowser::convert_resnames -pdb $inputPDB -o $outFiles(convert_resnames) -psf $inputPSF
    ::Dowser::convert_na_resnames -pdb $outFiles(convert_resnames) -o $outFiles(convert_na_resnames) -na $naType -psf $inputPSF
    ::Dowser::convert_na_termini -pdb $outFiles(convert_na_resnames) -o $outFiles(convert_na_termini) -split $naTerm -na $naType -psf $inputPSF
    ::Dowser::convert_names -pdb $outFiles(convert_na_termini) -o $outFiles(convert_names) -psf $inputPSF
    ::Dowser::convert_na_names -pdb $outFiles(convert_names) -o $outFiles(convert_na_names) -psf $inputPSF
  } else {
    ::Dowser::convert_resnames -pdb $inputPDB -o $outFiles(convert_resnames)
    ::Dowser::convert_na_resnames -pdb $outFiles(convert_resnames) -o $outFiles(convert_na_resnames) -na $naType
    ::Dowser::convert_na_termini -pdb $outFiles(convert_na_resnames) -o $outFiles(convert_na_termini) -split $naTerm -na $naType
    ::Dowser::convert_names -pdb $outFiles(convert_na_termini) -o $outFiles(convert_names)
    ::Dowser::convert_na_names -pdb $outFiles(convert_names) -o $outFiles(convert_na_names)
  }

  if { $forceKeepWaters == 1 } {
    ::Dowser::keep_waters -pdb $outFiles(convert_na_names) -o $outFiles(keep_waters)
    file copy -force $outFiles(keep_waters) $processedFile
  } else {
    ::Dowser::convert_hoh_hetatm -pdb $outFiles(convert_na_names) -o $outFiles(convert_hoh_hetatm)
    file copy -force $outFiles(convert_hoh_hetatm) $processedFile
  }

  if { $deleteProcFiles == 1 } {
    puts ""
    puts -nonewline "Dowser) Deleting intermediate files... "
    foreach filename [array names outFiles] {
      file delete -force $outFiles($filename)
    }
    puts "Done."
  }

  mol new [file join $workDir $processedFile] type pdb waitfor all

  puts ""
  puts "Dowser) *************************************************************"
  puts "Dowser) Processing of input file is complete. You may now run dowser."
  puts "Dowser) *************************************************************"
  puts ""

}

proc ::Dowser::GUI::rundowser_from_gui { dowser_command } {

  variable dowserHetero
  variable dowserProbe
  variable dowserSeparation
  variable dowserTypeFile
  variable dowserParmFile
  variable dowserXtalWater
  variable dowserLogFile
  variable processedFile
  variable workDir
  variable waterFiles
  variable waterFilesCount

  set argList {}
  lappend argList $processedFile
  lappend argList "-cmd"
  lappend argList $dowser_command
  lappend argList "-log" 
  lappend argList $dowserLogFile
  lappend argList "-hetero"
  lappend argList $dowserHetero
  lappend argList "-probe"
  lappend argList $dowserProbe
  lappend argList "-separation"
  lappend argList $dowserSeparation
  lappend argList "-xtal"
  lappend argList $dowserXtalWater

  if { $dowserTypeFile != {} } {
    lappend argList "-atomtypes"
    lappend argList $dowserTypeFile
  }
  if { $dowserParmFile != {} } {
    lappend argList "-atomparms"
    lappend argList $dowserParmFile
  }

  set argList [join $argList]

  ::Dowser::rundowser_wrapper $argList

  # After dowser-repeat, update processedFile
  if { $dowser_command == "dowser-repeat" } {
    set processedFile "ext_$processedFile"
  }

  incr waterFilesCount
  set fileName [file join $workDir "placed_waters_$waterFilesCount.pdb"]
  file copy -force [file join $workDir dowserwat.pdb] $fileName

  if { [catch { mol new $fileName waitfor all } err] } {
    tk_messageBox -type ok -message "Dowser did not place any additional water molecules."
    return
} else {
  lappend waterFiles $fileName
}

  set sel [atomselect top {noh}]
  tk_messageBox -type ok -message "Dowser placed [$sel num] water molecules."
  $sel delete
  
  return

}

# Adapted from pmepot gui
proc ::Dowser::GUI::fill_mol_menu {name} {

  variable usableMolLoaded
  variable currentMol
  variable nullMolString
  $name delete 0 end

      set currentMol [molinfo top]
      set usableMolLoaded 1

}

proc ::Dowser::GUI::combineWaters { } {

  variable combinePSF
  variable combinePDB
  variable waterFiles
  variable combinedPrefix

  variable selectcolor
  variable wc
  variable currentMol

  # Adapted from autoionize
  set combinePSF {}
  set combinePDB {}
  if {[molinfo num] != 0 && $currentMol != "none"} {
    foreach filename [lindex [molinfo $currentMol get filename] 0] \
            filetype [lindex [molinfo $currentMol get filetype] 0] {
      if { [string equal $filetype "psf"] } {
        set combinePSF $filename
      } elseif { [string equal $filetype "pdb"] } {
        set combinePDB $filename
      }
    }
    # Make sure both a pdb and psf are loaded
    if { $combinePSF == {} || $combinePDB == {} } {
      set combinePSF {}
      set combinePDB {}
    }
  }

  # If already initialized, just turn on
  if { [winfo exists .dowsercomb] } {
    wm deiconify $wc
    return
  }
  set wc [toplevel ".dowsercomb"]
  wm title $wc "Combine waters"
  wm resizable $wc 0 0

  set f [frame $wc.desc]
  label $f.desclabel  -text "Add waters placed by dowser to an existing psf/pdb combo"
  pack $f.desclabel
  pack $f -side top -padx 5 -pady 5 -expand 1 -fill x

  labelframe $wc.input -bd 2 -relief ridge -text "Initial structure" -padx 1m -pady 1m

  set f [frame $wc.input.input]
  set row 0

  grid [label $f.inpsflabel -text "PSF: "] \
    -row $row -column 0 -sticky e
  grid [entry $f.inpsf -width 45 -textvariable ::Dowser::GUI::combinePSF] \
    -row $row -column 1 -sticky ew
  grid [button $f.inpsfbutton -text "Browse" \
    -command {
      set tempfile [tk_getOpenFile]
      if {![string equal $tempfile ""]} { set ::Dowser::GUI::combinePSF $tempfile }
    }] -row $row -column 2 -sticky ew
  incr row

  grid [label $f.inpdbinlabel -text "PDB: "] \
    -row $row -column 0 -sticky e
  grid [entry $f.inpdbin -width 45 -textvariable ::Dowser::GUI::combinePDB] \
    -row $row -column 1 -sticky ew
  grid [button $f.inpdbinbutton -text "Browse" \
    -command {
      set tempfile [tk_getOpenFile]
      if {![string equal $tempfile ""]} { set ::Dowser::GUI::combinePDB $tempfile }
    }] -row $row -column 2 -sticky w
  incr row

  pack $f -side top -padx 0 -pady 5 -expand 1 -fill x
  pack $wc.input -side top -padx 5 -pady 5 -expand 1 -fill x

  labelframe $wc.waters -bd 2 -relief ridge -text "PDB files with placed waters" -padx 1m -pady 1m
  frame $wc.waters.list
  scrollbar $wc.waters.list.scroll -command "$wc.waters.list.list yview"
  listbox $wc.waters.list.list -activestyle dotbox -yscroll "$wc.waters.list.scroll set" -font {tkFixed 9} \
     -width 55 -height 3 -setgrid 1 -selectmode browse -selectbackground $selectcolor \
     -listvariable [namespace current]::waterFiles
  frame $wc.waters.list.buttons
  button $wc.waters.list.buttons.add -text "Add" -command [namespace code {
    set filetypes {
      {{PDB Files} {.pdb}}
       {{All Files} {*}}
    }
    set temploc [tk_getOpenFile -filetypes $filetypes]
      if {$temploc != ""} {lappend waterFiles $temploc}
  }]
  button $wc.waters.list.buttons.delete -text "Delete" -command [namespace code {
    foreach i [.dowsercomb.waters.list.list curselection] {
      .dowsercomb.waters.list.list delete $i
    }
  }]
  pack $wc.waters.list.buttons.add $wc.waters.list.buttons.delete -expand 1 -fill x -side top
  pack $wc.waters.list.list $wc.waters.list.scroll -side left -fill y -expand 1
  pack $wc.waters.list.buttons -side left
  pack $wc.waters.list
  pack $wc.waters  -side top -padx 5 -pady 5 -expand 1 -fill x

  set f [frame $wc.output]

  grid [label $f.dowserloglabel -text "Output prefix: "] \
    -row $row -column 0 -sticky e
  grid [entry $f.dowserlog -width 40 -textvariable ::Dowser::GUI::combinedPrefix] \
    -row $row -column 1 -sticky ew
  incr row

  pack $f -side top -padx 5 -pady 5 -expand 1 -fill x

  set f [frame $wc.button]
  set row 0

  button $f.combinebutton -text "Add placed waters to psf/pdb" \
    -command {
      ::Dowser::GUI::combine_waters_gui
    }

  pack $f.combinebutton -side bottom -expand 1 -fill x
  pack $f -side bottom -expand 1 -fill x -padx 5 -pady 5

}

proc ::Dowser::GUI::combine_waters_gui {} {

  variable combinePSF
  variable combinePDB
  variable waterFiles
  variable combinedPrefix

  ::Dowser::combine_waters -psf $combinePSF -pdb $combinePDB -dow $waterFiles -o $combinedPrefix

}

# This gets called by VMD the first time the menu is opened.
proc dowser_tk_cb {} {
  dowser_gui   ;# start the GUI
  return $::Dowser::GUI::w
}

