# `dragdrop_finder_fixes`

`DragDrop` takes the draggable element whose whole text is the locator, and the first match of a target
given as xpath.

- Review item: 13
- Branch: https://github.com/samir-mahendra/qweb/tree/dragdrop_finder_fixes
- Changes against `master`: https://github.com/samir-mahendra/qweb/compare/master...dragdrop_finder_fixes
- Needs: nothing

## What

- **The source.** Among the draggable elements, one whose whole text is the locator is taken before
  one whose text only contains it. White space around and inside the text is not compared. When no
  element has exactly the text, the elements that contain it are taken, in page order, as today.
- **An xpath target.** It is the first match of that xpath. `index` no longer applies to it.

The code change is 11 lines added and 7 removed in `QWeb/internal/dragdrop.py` and
`QWeb/keywords/dragdrop.py`.

## Why

**The source.** `_find_matches` collects every draggable element whose text contains the locator, and
the keyword takes the first. In a list of fields where "Owner Alias" stands before "Owner",
`DragDrop  Owner  Columns` drags "Owner Alias". Nothing fails: the wrong field is dragged and the
keyword passes. The test can only reach "Owner" with `index=2`, which breaks when the list changes.

**An xpath target.** `index` is documented as the index of the draggable element. The keyword also
passes it to the lookup of the target:

```python
target_elem = element.get_unique_element_by_xpath(target_locator, index=int(index - 1))
```

So `DragDrop  Owner  //div[@class="zone"]  index=2` looks for the second element of the target xpath.
When there is one drop zone the keyword fails to find its target, and when there are several it drops
on another one.

The case I met is the field list of the Salesforce report builder, where one field name is often the
start of another.

## What does not change

- A locator that is only part of a text finds the same element as before, when no element has exactly
  that text.
- The attribute matches (`title`, `aria-label` and the others) come first, as before.
- A target given as text is found by text and `target_anchor`, as before.
- How the drag is made.

## What does change, besides the fix

- A test that today passes `index=` to reach the element with the exact text, past the ones that
  contain it, has to drop that index: the exact match is now the only match, so `index=2` is out of
  range.
- A test that relied on `index` also choosing among the matches of an xpath target has to write that
  into the xpath.

## Reproduce

The drag itself uses the real mouse, so the browser test does not drag. It asks the finder that
`DragDrop` uses which element it would take.

`test/resources/dragdrop_finder.html` has two draggable elements, "Owner Alias" first and "Owner"
second.

| | `dragdrop_finder.robot` |
|---|---|
| `master` (46c0e47) | 2 of 3 pass |
| This branch | 3 of 3 pass |

On `master` the locator "Owner" gives `owner_alias != owner`. The two other tests, a partial text and
the whole longer text, pass on both.

```
cd test && python -m robot -v BROWSER:chrome -s dragdrop_finder acceptance
```

## Tests

- Unit: `test/unit/test_dragdrop_finders.py`, 7 new tests: four on the source, three on the target (the
  keyword run with the mouse library replaced). On `master` 3 of them fail. The unit suite is 143 of
  143.
- Acceptance: `dragdrop_finder.robot`, 3 new tests, as above.
- Whole acceptance suite (macOS, Chrome 157, headed, the tag exclusions of the macOS job): 514 of 514. On `master`: 511 of 511. This includes the existing `dragdrop.robot`, which does drag with the real mouse.
- `mypy`, `ruff check`, `flake8` and `pylint` on `QWeb`: the same output as on `master` (Python 3.11,
  the versions of `requirements_test.txt`).
