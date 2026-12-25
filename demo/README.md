# Go and see

Five of our results, running while you watch. No proofs, no installation: steer the boat, turn the knobs, and see whether we are right.

| | What to try |
|---|---|
| **How far away is that boat?** | Leave the course steady and nothing is ever learned. Push, and watch the outlines fade. Then try the wild weave |
| **Two machines, one address** | Your browser and a Worker on Cloudflare work out the same address, with separate code |
| **Half the digits, and deeper** | Drag the zoom past 10^15 |
| **Where do the errors stop?** | Throw rotations until you are tired. The line holds |
| **One network, many costumes** | Dress a network up. Its common form gives it away |

The papers are in [`../series`](../series/README.md).

## Put it on Cloudflare

With Node installed and `npx wrangler login` done once:

```sh
cd demo
npm install
npx wrangler deploy
```

It prints the address, `https://plato-go-and-see.<your name>.workers.dev`. It fits the free plan: static files, and one small Worker without a database or secrets. To try it on your own machine first: `npx wrangler dev`.

## How it is made

- `public/`: the page. All the arithmetic is at the top of `app.js`, apart from the drawing.
- `src/worker.js`: the other machine. It answers `/api/cell?d=3,-1,2&level=20` and nothing else. It shares the tables with the page, and no code.
- `public/data.json`: the tables, a small trained network and 497 digits (scikit-learn's), made by `make_data.py`.
- `npm test`: the page, the Worker and the addresses printed in paper 2 must agree, and every demonstration must show what its paper says.

Opened without a Worker behind it, the page works too, and says that the second machine is missing.

Writing the test caught the page boasting. It called "reverse half way" the best that the engine can do. With the strong engine of the first version, holding the push did just as well, as paper 8 says it may. The engine is gentler now, and the sentence is true.
