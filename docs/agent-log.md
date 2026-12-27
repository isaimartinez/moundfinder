# Agent log

What went wrong while making this test, how it was noticed, and the rule that it left.

## Phase 0: does the data exist?

### A "5 m" model in the LiDAR folder that is not LiDAR

INEGI's newer models have the same resolution and are in the same web folder as the LiDAR ones. Several sheets around Tamtoc have them, and by the title they looked like a more recent flight.

**Noticed** by downloading one and reading its metadata: it comes from satellite photos.
**Rule:** the title and the folder do not say how something was measured. Read the metadata.

### An empty search proves nothing

The first searches for the sheet of Tamtoc came back empty. That could also mean that the search was badly made.

**Noticed** before writing the result down, by asking for INEGI's own example sheet, which did come back with its LiDAR.
**Rule:** first a control that has to be found, and then the empty one.

### The cell is not the measurement

The request compared the size of a mound with the cells of 5 m. The slides of INEGI give the density of the points, and it is lower than one per cell.

**Noticed** by looking for the density that the table asked for.
**Rule:** count points on the mound, and not only cells.

### One number, two versions

The 60 mounds of the catalog were confirmed. The book behind them says 60 in one chapter and 56 in another.

**Noticed** by going to the book for the sizes.
**Rule:** follow a number to where it was first counted.

### The whole catalog, one page at a time

Listing every sheet of the state in order took more than two minutes and had to be stopped. Asking only for the sheets around Tamtoc, four at a time, took three seconds.

**Rule:** ask for what the question needs.

## Change of scope

### Too many requests

A small piece of the English LiDAR was asked for, to check that it exists. The server answered that there were too many requests, and again after a pause. It was not asked a third time, and `STATUS.md` says that it was not verified.

**Rule:** when a server says to wait, stop, and write down what was left unchecked.

## Phase 1

### An installation that touched more than was said

The owner was asked about PDAL "with 15 dependencies". Homebrew also updates what is already installed, and that was not looked at before asking. The first try added 20 packages and updated `abseil`, `protobuf` and `snappy`. That left the `onnx` and `openvino` libraries pointing to files that are not there any more. `ffmpeg` and `watchman` still open.

It also looked finished when it had failed, because the command ended in `| tail`, and the exit code was the one of `tail`.

**Rule:** before asking to install something in the whole system, run `brew install --dry-run` and say what it updates. Never hide the exit code behind a pipe.

### A download that was cut

The server closed the connection at 169 MB, and it cannot continue a download. The script now tries three times and tests the whole ZIP before it accepts it.

### The reference had a hole

The mapping looked complete. Comparing it with the protected list showed 37 records with no barrow drawn. Without that, a detector that found them would have been marked as wrong.

**Rule:** compare a reference with a second source before trusting it.

## Phase 2

### A shade that hid the shape

The first light view was the mean of eight equal lights. They cancel: the ground looked flat, and the steepest sides turned black. No check failed, and it was only found by looking at the picture. It now uses four lights with a weight for each side, tested with a cone of 20 degrees.

**Rule:** look at each picture before believing it, and test it with a shape whose answer is known.

## Phase 3

### A bank that passed as a mound

In the invented terrain, the end of a long block passed as a round mound. The plane that takes out the tilt of the ground was following the block, and hid it. It now uses a wider ring and is not moved by a few high points. The same test then left it out.

**Rule:** the invented terrain must also have what should not be found: a bank, a block, a hole and a hill.

### A comparison that could not fail

The command that repeats everything compared the new result with the old one, and went on even if they were different. In `sh -e`, a command that fails before `&&` does not stop the script. It was seen by reading it, and then tested with a changed result.

**Rule:** run each comparison once with something that is wrong.

## Phase 4

### A result that looked too good

At 0.06 points per m², one every 4 m, the detector was still finding almost the same. Before believing it, two checks were added: almost no points, where it has to find nothing, and worse heights. The first one passed. The second one showed that 0.06 only works with very good heights, and that changed the advice to 0.5.

**Rule:** when a result is better than expected, look for the condition that makes it possible.

## Phase 5

### The answer was in a footnote

NOM-107 and the monuments law do not mention drones over archaeological zones. For a while the plan was going to say that no rule was found. It was in a footnote of a guide for conservation projects, and it names LiDAR.

**Rule:** "it was not found" says where it was looked for. The rules of flying are not the rules of the place.

### A rule of the project that the law does not allow

The end of INEGI's rule was almost left unread, because the permit itself was already clear. That part says that a copy of the data has to be given. It is against the first rule of this project.

**Rule:** read what happens after the permit, and not only how to get it.

## Phase 6

### Three groups with exactly the same numbers

The first summary said that the ground had 6.47 points per m² under trees, in between and in the open. The hits were right, but these numbers were all from the last tile: the values were read after the loop had ended. The checks passed, because none of them had two tiles. It was seen because a forest cannot let through the same as a field.

**Rule:** if two groups that have to be different give the same number, the mistake is in the count.

### A list that did not exist

The plan of phase 5 offered this test with a published LiDAR, and said that its list of mounds was not checked. There was none. The test changed to invented mounds, which answers a smaller question, and the first line of the result says it.

**Rule:** before offering a test, check that there is something to compare with.

### The same word for another thing

The list of Cambodia was offered as "mounds drawn one by one". Its class of mounds also has the banks of canals and reservoirs, and the average one is as big as a circle of 82 m. It was seen by dividing the area by the number, before asking anybody for access.

**Rule:** before asking for data, read how it defines the thing, and calculate its average size.

## Phase 7

### A number that was not a number

On ground that is exactly flat, a rounding error gave a square root of less than zero, and the places next to it could never be marked. Nothing failed: it was only a warning in the log of a long test. It was fixed, and the script now stops if a measure is not a valid number.

**Rule:** read the warnings of a test before its result.

### Two files that were the same because one was not finished

After the fix, the density test was repeated, and its result was "identical". The new run had not finished, so the file was compared with itself. It was seen because the log was empty, and the test was run again.

**Rule:** before comparing a result with the one before, check that the new one was written.
