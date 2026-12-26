# ultitube-fixation-ring-mounting-bracket

A bracket that mounts the [Aqua Computer fixation ring for ULTITUBE reservoirs](https://shop.aquacomputer.de/Water-Cooling/Reservoirs-Accessories/Accessories-for-ULTITUBE/Fixation-ring-for-ULTITUBE-reservoirs::3857.html) to a 140 mm fan mounting position, modelled on the [Aqua Computer mounting bracket 140 mm fan mount for ULTITUBE fixation ring](https://shop.aquacomputer.de/Water-Cooling/Reservoirs-Accessories/Accessories-for-ULTITUBE/Mounting-bracket-140-mm-fan-mount-for-ULTITUBE-fixation-ring::4260.html).

```shellsession
$ uv run ultitube-fixation-ring-mounting-bracket out
```

![ultitube_fixation_ring_mounting_bracket.png](ultitube_fixation_ring_mounting_bracket.png)

The tabs are fastened to two fan mounting holes of the radiator through the 4 mm holes, and the fixation ring is fastened to the bridge through the 3 mm hole.

The sheet thickness, the width, the overall height, the hole diameters and the distance from the radiator holes to the ends are measured on the Aqua Computer bracket. The bend angle, the position of the bends and the chamfers of the ends are estimated from its product photo.

## Development

```shellsession
$ uv run mypy
$ uv run ruff check
$ uv run ruff format --check
```
