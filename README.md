# Social and operations projects

3D product campaigns and small tools for running an online shop, from the first reel to the packed order.

[See them live](https://tanisq-pandey-ops.vercel.app)

| | | |
|---|---|---|
| ![Detent](docs/detent.webp) | ![Ringlet](docs/ringlet.webp) | ![Dimple](docs/dimple.webp) |
| **[Detent](https://tanisq-pandey-ops.vercel.app/detent/feed/)**: Instagram launch, 3D builder and order desk for a macro pad | **[Ringlet](https://tanisq-pandey-ops.vercel.app/ringlet/)**: campaign for a coiled cable | **[Dimple](https://tanisq-pandey-ops.vercel.app/dimple/)**: from a reel comment to an order for a desk lamp |

| | | |
|---|---|---|
| ![Planner](docs/planner.webp) | ![Make it right](docs/fix.webp) | ![Report](docs/report.webp) |
| **[Post planner](https://tanisq-pandey-ops.vercel.app/tools/planner/)** | **[Make it right](https://tanisq-pandey-ops.vercel.app/tools/fix/)**: help with order problems | **[Monday report](https://tanisq-pandey-ops.vercel.app/tools/report/)** |

## Run it
```bash
node test/serve.mjs 5501
```
Open http://127.0.0.1:5501/detent/build/ to start with the 3D builder. The other pages are at `/detent/feed/`, `/detent/desk/`, `/ringlet/`, `/dimple/`, `/tools/planner/`, `/tools/fix/` and `/tools/report/`.

## Built with
Plain HTML, CSS and JavaScript, three.js, and Blender models written in Python (`blender/`).

## Good to know
Detent, Ringlet and Dimple are made-up brands. Orders are samples saved in your own browser, and replies are saved templates, not AI.
