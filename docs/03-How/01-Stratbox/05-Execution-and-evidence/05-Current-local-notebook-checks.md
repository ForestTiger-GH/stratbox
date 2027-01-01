# Which notebook check just passed?

**Read the line immediately before and after each check.** The local catalogue exercise can pass after a task reports a missing library. It can also pass before a source export fails. Keep those three outcomes separate.

This current guide covers the six notebooks in `examples/notebooks/checks` at `9340d34e` with requested source `e082529b`, Stratbox `26.1229.1437`. It describes the supplied cells in order, with Python assertions enabled. It cannot establish that a given run completed. If the file instead belongs to the eight analytical clients, follow the [trial notebook steps](04-Current-notebook-steps.md).

The [trial and qualification checks](../01-Discovery-and-preparation/06-Current-notebook-copies.md#3-read-the-preview-and-execution-evidence) concern eight analytical clients. Their execution counts do not cover the six examples below.

## Contents

1. Recognize the example before repeating a cell.
2. Locate the code and the data directory.
3. Read the dependency report and catalogue result.
4. Distinguish the optional source ZIP from a data export.

## 1. Which notebook is open?

The six examples have numbered names from `00_Start_Here` through `05_Regional_Mart`. Use a separate fresh Python 3.11 or later kernel for each. Check the settings before continuing. These examples use local data directories. A host requiring the managed client can stop them at setup. Use the supported client for that environment.

| What you have | What to read |
| --- | --- |
| An eight-task library report and a catalogue line | Use §3 below. They belong to the start notebook. |
| A run ID and a comparison of tables or workbooks | Find [the object that the example reopened](06-Current-example-readback.md). |
| A ZIP of eight notebooks | Inspect the actual names. The supplied trial ZIP contains the eight clients under `notebooks/`. The six checks are separate. |
| A ZIP containing `stratbox/src/stratbox` | Check §4. This can be a source export from the start notebook. |

The start notebook has five numbered sections and five code cells. Each of the other checks has five numbered sections and **six** code cells. The extra cell defines helpers after loading the library. Follow the headings. The last code cell in these examples has a different purpose from the diagnostic cell in a trial client.

## 2. Locate the code and the data

In Jupyter, choose `PROJECT` for the intended source project if discovery is ambiguous. It should contain `pyproject.toml` and `src/stratbox/__init__.py`. An explicit choice takes precedence over the configured source directory. Otherwise discovery needs one eligible project. Check the resolved import location and the reported build. After a conflict with another loaded copy, keep the diagnostic and restart in a fresh kernel with the intended source. A requested revision printed from Settings does not identify a local checkout.

In hosted Colab leave `PROJECT` unset. First use may retrieve the public library even for synthetic data. The six checks can reuse the remembered source folder for the same requested revision. They include the root README in their selection. The [eight trial clients](../01-Discovery-and-preparation/05-Current-library-copy.md#2-check-the-expected-files) omit it on hosted extraction and have a separate tree comparison before reuse. An unchanged version display cannot certify a remembered folder.

Record the printed **output directory** before repeating setup. `WORK_DIR` chooses the parent. The default parent is `StratboxLab` in the current directory or under `/content` on the hosted path. Successful directory selection creates a new run folder and assigns its `data` child as the root. A later source or package failure can leave that folder in place. Repeating setup can point the notebook at a different one. Keep the original root and run ID together.

## 3. Read the start notebook in two passes

First read the row for the task you intend to use. Check the environment, input format, actual profile and whether a module is required, conditional or still awaiting a check. For the regional row this notebook asks about `ru-core-escrow`. A missing output writer can prevent workbook creation even when every input is already a record. A conditional archive reader may only matter once an actual file needs opening.

A missing task or interrupted inspection can leave the other rows available. A blocked check can depend on an earlier failure. Resolve that first. A printed installation suggestion makes no change to the kernel.

Then read **Exercise the core**. The expected catalogue has 106 commands, 64 operations, seven scenarios and two cascades. A different count prints a message. The cell separately checks four named actions, inspects a small CSV and compares the identity of a local space before and after reopening it without creation. For example, an extra unrelated action can change the total to 180 while leaving those checks intact.

A PASS on this line supports those checks within that run. Keep a count warning and any failed task row visible. The next hosted source export can still be pending.

## 4. Check the file offered

On the hosted path with `EXPORT_SOURCE` enabled, the final cell in `00_Start_Here` creates a source ZIP under the run folder. It selects the library, project declaration, README and LICENSE from the chosen tree. It leaves out notebook clients and installed dependencies. The archive is created exclusively. A repeat with the same name can stop because the previous file is still there. Inspect it before deciding whether a separate copy is needed.

The ZIP check reads the archive and reports its member count and size. With the default `DOWNLOAD_ZIP = False` it makes no browser download request. Even when enabled in a hosted session, an offer leaves the actual receipt to be checked at the destination.

For examples 01 through 05, preserve a needed ZIP before repeating the writing cell. These cells can replace the existing path. A failure during replacement can leave an incomplete file. Check the actual members against the [specific comparison for your example](06-Current-example-readback.md).
