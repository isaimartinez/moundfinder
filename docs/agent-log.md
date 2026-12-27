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
