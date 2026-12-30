# CNC VOX · ELECNC1836 Fusion postprocessor

CNC VOX uses this Autodesk Fusion postprocessor to generate `.nc` files for its three-axis Blue Elephant ELECNC1836 router running Centroid CNC12.

## Authors and origin

| Contribution | Author |
| --- | --- |
| ELECNC1836 configuration and maintenance | [CNC VOX](https://www.cncvox.com.au/) |
| Centroid milling modifications | swissi (swissi-005) |
| Original Centroid postprocessor | Autodesk, Inc. (revision 42680, 9 March 2020) |

The original source notice remains in the postprocessor. Copyright (C) 2012-2020 by Autodesk, Inc. All rights reserved.

## Version 9

The cloud machine uses `cloud://Centroid_Mill_CNC_VOX_ELECNC1836.cps`. The post requires Autodesk CAM post engine revision 50198 or later. Keep the existing filename when updating the cloud library.

### Tool details during M6

**CNC12 → Display tool information during M6** is on by default. It works independently of **Write tool list** and **Write CNC12 Info Variables**. Leave the latter off for compact patterns. If the controller uses these variables for another purpose, turn off the M6 display option before posting.

Pair the post with the [CNC VOX M6 macro](https://github.com/Mousali/centroid-cnc12-mfunc6). Its separate licence applies to the macro and its documentation. This repository retains its original authorship and copyright notices.

Immediately before each tool change the post clears `#31653`, writes five text lines to `#390–#394`, then sets `#31653` to the requested T number. The macro consumes that number on entry using `#31654`. A missing or mismatched number leaves the original number-only prompt. If execution stops between the last assignment and M6, clear `#31653` before restarting. Check the full [macro variable list and commissioning instructions](https://github.com/Mousali/centroid-cnc12-mfunc6#before-installation) before use.

The message contains the Fusion tool description (or tool comment), type, diameter, applicable taper and corner radius, and the lowest Z for that tool across the posted sections when available. Units follow the NC output. Each string is limited to 80 characters. Longer names can use two lines. The post warns if it truncates a field. The T number remains authoritative.

Compact patterns keep the message and tool change outside the repeated moves. With the display option off, the post omits all seven message assignments.

### Version 9 verification

Autodesk CAM Post Processor 5.447.0 produced 13 tool changes across five comparison runs. With the display off, output matched Version 8 after excluding timestamps. With it on, only the message assignments differed after excluding timestamps. Separate tests covered T154 and four simulated cutting and drilling patterns with and without a spindle dwell. These are offline tests. Verify the machine configuration and operator prompt on the controller.

### Compact pattern loops (TEST ONLY)

**Motion and cycles → Compact pattern loops** defaults to off. It is an experimental option for CNC12. The standard output is unchanged with this option off.

For best results, select **Order by tool** or **Order by operation** in the Fusion pattern. The post only combines consecutive instances of the same operation. **Preserve order** can alternate tools, which leaves those operations expanded.

The post checks the emitted metric moves for a constant XY translation across a line or a complete rectangular grid. It requires a compatible G28, G90, tool change and G54–G59 entry, and supports an optional spindle-start dwell. It keeps the tool change, spindle start, dwell and length compensation outside the loop. Simple radius-format cutting and G81 drilling can qualify. The post keeps expanded blocks if it cannot verify the match or if the loop is larger. Disable sequence numbering, separate words, optional sections and custom start or end commands for the trial. Manual pass-through code is rejected when the option is on.

The loop uses **#147–#149** and **N7000–N8999**. Check those ranges against local macros and verify CNC12 macro support before use. Do not start midway through a loop. Verify the complete program in simulation. The tests below compare generated instructions in software and do not establish machine compatibility.

In a 2 × 2 pattern with 200 mm spacing, the pocket and drilling operations produced two loops. With stock graphics and spindle-start delays enabled the pattern fell from 449 lines to 160. Software expansion matched the original NC blocks, including both dwell commands. The test with alternating tool changes stayed expanded.

### Job header on Windows

Install [CNCVOX1836Header](CNCVOX1836Header/) on each posting PC. Save the folder with both its Python file and manifest. In Fusion, open **Scripts and Add-Ins**, add the folder under **Add-Ins**, run **CNCVOX1836Header** and enable **Run on Startup**. Open Post Process again after installation. Selecting the cloud post alone does not install this helper.

The header lists the parent Fusion folder as the client, design, Brisbane ISO timestamp, setup, program comments, WCS and the generating user when available. User parameters and named model dimensions each get a line, with favourites first. Automatic model names such as `d50` and `d35_1` are omitted. Explicit user parameters are retained even if their names follow that pattern. Review the NC file for confidential values before sharing it. Long header lines are limited to 120 characters. Parentheses in values become square brackets.

The helper refreshes a local JSON snapshot in the personal Posts folder on document activation, save and opening Post Process. The post checks the document, cloud file, version and snapshot age. If the client or parameters show **Unavailable**, check that the helper is running and reopen Post Process to refresh the 15-minute snapshot. An unsaved design has no cloud folder.

### Machine and cycle settings

- The post supports machine simulation and checks configured travel, tool limits and spindle speed when available. Check the actual fixture and reference positions independently.
- Optional **Stock bounds** emits CNC12 graphics comments. **Fine 3D linearisation** changes post tolerance from 0.01 mm to 0.002 mm. Both default to off.
- **Verified rigid tapping** defaults to off. Enable it only after verifying the spindle synchronisation, encoder and CNC12 configuration. This option supports pitch output and full-retract peck tapping.

## Using the post

1. Download [Centroid_Mill_CNC_VOX_ELECNC1836.cps](Centroid_Mill_CNC_VOX_ELECNC1836.cps). Keep the filename intact.
2. In Fusion's Manufacture workspace, import the file into a local Post Library for evaluation. Keep the existing cloud post available for comparison.
3. Select the ELECNC1836 setup and confirm the selected post, work offset, tool numbers and retract settings before posting.
4. Review the generated program and simulate the toolpaths before running on the machine. Check the G28 return path against the actual machine and fixtures.

## Custom end-of-job parking

Select **Custom machine XY (G53)** under **XY-Positions at End of Job**. Enter both **Park X (machine mm)** and **Park Y (machine mm)** as absolute machine coordinates in millimetres. The post converts these values to the NC output units. The default remains **No Move**.

Choose a configured Z return under **Z-Positions at End of Job**. With custom parking selected, the post issues the Z return, requests spindle stop with `M5`, then issues an absolute `G90 G53` rapid to the selected X and Y before `M30`. There is no additional wait for spindle standstill.

Posting fails if the Z return is disabled, either coordinate is missing or invalid, or the target falls outside the ELECNC1836 Fusion profile (X −40 to 1840 mm, Y −40 to 3620 mm). Verify the controller travel limits, Z return and clearance over the full parking path before use. The post cannot check the physical setup.

When XY return is set to G28 and the machine provides home coordinates, the post uses a G53 rapid to the configured axes. Otherwise it uses G28. All XY returns require a Z return.

## Program number and filename

**Name/number** is the CNC12 program number. The default numeric check accepts 1 to 99999 and excludes 9100 to 9999. A value such as `1001` is valid.

**File name** is separate. The CNC VOX cloud workflow uses this pattern from the post's `longDescription` field.

```text
{BrisbaneDate}_{FusionFolder}_{documentName}_{nc_program_setup_name}_{nc_program_comment}.nc
```

Automatic naming depends on the separate `CNCVOX1836Names` Fusion add-in and the configured cloud post. The filename add-in and machine definition are installed separately. The included header add-in only supplies header data.

## Default settings

| Setting | Value |
| --- | --- |
| Safe retract and end-of-job Z return | G28 |
| End-of-job XY return | None |
| Rotary axis | None |
| Arc output | Radius mode, 90° maximum sweep in this mode |
| Maximum tool number | 200 |
| Duplicate tool number check | Enabled |
| Sequence numbers and optional stops | Disabled |

## Version 7 verification

Offline checks cover post options, rejection of invalid parking targets, configured machine limits, tapping and linearisation. The header change preserved all non-comment lines across nine Fusion test programs. Physical machine testing remains outstanding.

## Initial verification

The first import removes extra blank lines and trailing whitespace from the CNC VOX cloud copy. All non-blank lines match after trimming trailing whitespace.

Autodesk CAM Post Processor 5.447.0 produced byte-identical NC output before and after cleanup for the **2D Milling Single Tool**, **2D Milling** and **Drilling Cycles** samples. These samples report `UNNAMED`, so both runs used `--property forceNumeric false`. The post retains its numeric default. These offline comparisons do not verify physical machine operation.
