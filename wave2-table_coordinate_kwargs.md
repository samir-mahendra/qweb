# `table_coordinate_kwargs`

Table coordinates in `TypeText`, `ClickCheckbox` and `DropDown` honour `partial_match`, through one
shared function.

- Review item: 18 and 19
- Branch: https://github.com/samir-mahendra/qweb/tree/table_coordinate_kwargs
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...table_coordinate_kwargs
- Needs: nothing

## What

- A new function `table.resolve_cell(coordinates, anchor, **kwargs)` returns the cell that the
  coordinates name in the table set with `UseTable`. It passes `partial_match` to the lookup, as
  `ClickCell` does, and nothing else.
- `TypeText`, `ClickCheckbox` and `DropDown` each had the same four lines for this. They now call the
  function.
- Without `UseTable` the function raises `QWebInstanceDoesNotExistError`.

The code change is 27 lines added and 18 removed in four files.

## Why

**The argument was dropped.** With coordinates such as `r2/c?Name`, `partial_match` decides whether
`c?Name` is the header with exactly the text "Name" or the first header that contains "Name".
`ClickCell` passes its keyword arguments to the lookup. The other three called
`table.get_table_cell(locator, anchor)` with no arguments, so `partial_match=False` on the call had no
effect there, and the same coordinates named one cell in `ClickCell` and another in `TypeText`.

On a table with the columns "Full Name" and "Name", `TypeText  r2/c?Name  Pat  partial_match=False`
types into "Full Name".

**The error.** The three keywords called `Table.ACTIVE_TABLE.update_table()` and checked for a missing
table after it. With no `UseTable` that call is on `None`, so the keyword failed with
`AttributeError: 'NoneType' object has no attribute 'update_table'` and the check below it never ran.

## What does not change

- Without `partial_match` on the call the setting `PartialMatch` decides, as before. With its default
  the first header that contains the text is taken, as today.
- Coordinates without a header text (`r2c3`) name the same cell as before.
- Only `partial_match` is passed on. Other keyword arguments of the three keywords do not reach the
  lookup, as before.

## Reproduce

`test/resources/table_coordinates.html` has one table whose header texts contain one another: "Full
Name" and "Name", "Not Active" and "Active", "Sub Type" and "Type". Each cell of the row below holds a
field.

| | `table_coordinates.robot` |
|---|---|
| `master` (46c0e47) | 1 of 4 pass |
| This branch | 4 of 4 pass |

On `master` the three tests with `partial_match=False` act on the wrong column (`the value of #name:
!= Pat`, and the same for the checkbox and the dropdown). The test of the default passes on both.

```
cd test && python -m robot -v BROWSER:chrome -s table_coordinates acceptance
```

## Tests

- Unit: `test/unit/test_table_resolve_cell.py`, 10 new tests: the function itself, each of the three
  keywords passing its arguments, and each of them without `UseTable`. The function is new, so on
  `master` all 10 fail. The unit suite is 146 of 146.
- Acceptance: `table_coordinates.robot`, 4 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 515 of 515. On `master`: 511 of 511.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
