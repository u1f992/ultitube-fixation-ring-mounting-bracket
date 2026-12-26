# ultitube-fixation-ring-mounting-bracket

A bracket that mounts the [Aqua Computer fixation ring for ULTITUBE reservoirs](https://shop.aquacomputer.de/Water-Cooling/Reservoirs-Accessories/Accessories-for-ULTITUBE/Fixation-ring-for-ULTITUBE-reservoirs::3857.html) to a 140 mm fan mounting position, 32 mm above the mounting face, 37 mm beside the row of fan mounting holes and 25 mm from the middle of that row.

```shellsession
$ uv run ultitube-fixation-ring-mounting-bracket out
```

![ultitube_fixation_ring_mounting_bracket.png](ultitube_fixation_ring_mounting_bracket.png)

The tabs are fastened to two fan mounting holes of the radiator through the 4.5 mm holes, and the fixation ring is fastened to the bridge through the 3.5 mm hole. The four bends are parallel to each other, and the legs between them are skewed to reach the bridge.

The sheet thickness, the strip width and the distance from the radiator holes to the ends follow measurements of the [Aqua Computer mounting bracket 140 mm fan mount for ULTITUBE fixation ring](https://shop.aquacomputer.de/Water-Cooling/Reservoirs-Accessories/Accessories-for-ULTITUBE/Mounting-bracket-140-mm-fan-mount-for-ULTITUBE-fixation-ring::4260.html), and the holes are 0.5 mm larger in diameter than the holes measured on it. The distance from the radiator holes to the bends and the chamfers of the ends are estimated from its product photo.

## Development

```shellsession
$ uv run mypy
$ uv run ruff check
$ uv run ruff format --check
```
