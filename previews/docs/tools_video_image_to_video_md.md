> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Image to Video API

> Convert static images into dynamic video content with AI-generated motion.

## Overview

Image to Video converts static images into dynamic video content with AI-generated motion and cinematic effects. The API analyzes images and creates realistic movement, camera motion, and environmental effects to bring still photos to life.

**Processing:** See recent [typical API-job times](https://docs.magichour.ai/api-reference/processing-times.md). Jobs run
asynchronously, and duration varies with the input, selected settings, and queue load.

> [card] [Image to Video API reference](https://docs.magichour.ai/api-reference/video-projects/image-to-video.md)
>
> Request fields, responses, and examples

> [card] [API quickstart](https://docs.magichour.ai/get-started/quick-start.md)
>
> Install an SDK and complete your first generation

Check [API pricing](https://docs.magichour.ai/billing/overview.md) and [model credit costs](https://docs.magichour.ai/api-reference/models.md), then [create an API key](https://magichour.ai/developer?tab=api-keys\&ref=docs-tool-image-to-video\&utm_source=docs\&utm_medium=referral\&utm_campaign=tools).

To try Image to Video without code, use the [browser tool](https://magichour.ai/products/image-to-video?utm_source=docs\&utm_medium=referral\&utm_campaign=tools).

## Choose a video API by input

| If you have… | Use |
| :- | :- |
| A photo to use as the opening frame | [Image to Video](https://docs.magichour.ai/api-reference/video-projects/image-to-video.md) |
| A text prompt, with or without reference media | [Text to Video](https://docs.magichour.ai/api-reference/video-projects/text-to-video.md) |
| An existing clip you want to edit | [AI Video Editor](https://docs.magichour.ai/api-reference/video-projects/ai-video-editor.md) |

* **Image to Video:** Set `assets.image_file_path`. On supported models, add `assets.end_image_file_path` to set the last frame.
* **Text to Video:** Write a `style.prompt`. On supported models, mention each optional reference as `@name`. A reference does not set the first or last frame.
* **AI Video Editor:** Set `assets.video_file_path` and describe the edit in `style.prompt`. Supported models can also take image references.

All three requests require `end_seconds`. For AI Video Editor, it is the end time in the source clip.

## How It Works

1. **Provide a source image** - Upload the image you want to animate
2. Add a prompt to guide movement, or let the model choose.
3. **API generates the video** - AI creates natural motion and effects
4. **Download the result** - Retrieve your animated video

## Use Cases

For a complete product demo workflow, follow the [product video starter recipe](https://docs.magichour.ai/get-started/starter-recipes.md). It covers image preparation, video generation, and downloading the result.

* **Social media content** - Turn photos into engaging video posts
* **Marketing videos** - Create dynamic content from product photos
* **Storytelling** - Bring static images to life for narratives
* **Real estate** - Animate property photos for virtual tours
* **E-commerce** - Dynamic product showcases

## Best Practices

### Source Image Quality

> [!TIP]
>
> **Use high-quality images with clear subjects** - Better images produce smoother, more realistic
> animations.

* **High resolution** - At least 720p for best results
* **Clear subjects** - Well-defined elements animate better
* **Good composition** - Leave "room" for motion in your frame
* **Appropriate content** - Images with implied motion work well

### Motion Prompts

The motion prompt is optional. Use it to describe the movement you want:

**✅ Good prompts:**

* "Camera slowly panning right, leaves gently swaying in wind"
* "Zoom in on the subject with slight parallax effect"
* "Water rippling, clouds moving slowly across the sky"
* "Person walking forward, hair blowing in breeze"

**❌ Avoid:**

* No motion description: "A beautiful landscape"
* Impossible physics: "Person flying through wall"
* Conflicting motions: "Zoom in and zoom out simultaneously"

### Image Types That Animate Well

| Image Type | Animation Potential | Tips |
| :- | :- | :- |
| Landscapes | Excellent | Add wind, water, cloud motion |
| Portraits | Good | Subtle movements, blinks, breathing |
| Product photos | Moderate | Camera motion, lighting effects |
| Abstract art | Excellent | Morphing, flowing effects |

## Model selection

At five seconds and 480p, `model="default"` selects `ltx-2.5` on Free and `seedance-1.5` on paid plans. Set the model explicitly to reproduce a quoted price. The examples below set `model="ltx-2.5"` and use 120 credits for a five-second clip without audio.

Other current options include `gemini-omni-1.2`, `minimax-h3`, `seedance-2.0-mini`, `seedance-2.5`, and `veo3.1-lite`. Check the [API reference](https://docs.magichour.ai/api-reference/video-projects/image-to-video.md) for each model's supported durations, resolutions, and audio settings. Audio is disabled by default. With `gemini-omni-1.2`, set `audio: true` to include audio at the same credit rate.

For a final reference frame, set `assets.end_image_file_path` on a supported model. If you use `seedance-2.0-mini`, omit this field. For an end frame with `seedance-2.0-fast`, use 480p or 720p. End-frame support can depend on resolution and duration; for example, Google Omni 1.2 supports an end frame on clips up to 10 seconds, and Veo 3.1 variants support it on clips up to eight seconds.

## Code Examples

### Basic Image to Video

```python Python theme={null}
from magic_hour import Client
import os

client = Client(token=os.getenv("MAGIC_HOUR_API_KEY"))

job = client.v1.image_to_video.create(
    assets={
        "image_file_path": "https://raw.githubusercontent.com/runshouse/Sample_Assets/main/sunset.jpg"
    },
    style={
        "prompt":  "Sunset landscape with subtle parallax effect while panning, clouds moving cinematic depth"
    },
    end_seconds=5,
    name="Sunset Animation",
    model="ltx-2.5",
    resolution="480p",
)
print(f"Project ID: {job.id}", flush=True)

result = client.v1.video_projects.check_result(
    id=job.id,
    wait_for_completion=True,
    download_outputs=True,
    download_directory=".",
    max_wait_seconds=600,
)

if result.status != "complete" or not result.downloaded_paths:
    raise SystemExit(f"Project {job.id}: {result.status}. No video saved. {result.error or ''}")

print(f"Saved: {result.downloaded_paths[0]}")
print(f"Credits charged: {result.credits_charged}")
```

```javascript Node.js theme={null}
import { Client } from "magic-hour";

const client = new Client({ token: process.env.MAGIC_HOUR_API_KEY });

const job = await client.v1.imageToVideo.create({
  assets: {
    imageFilePath: "https://raw.githubusercontent.com/runshouse/Sample_Assets/main/sunset.jpg",
  },
  style: {
    prompt:
      "Sunset landscape with subtle camera movement, gentle parallax effect, cinematic depth",
  },
  endSeconds: 5,
  name: "Sunset Animation",
  model: "ltx-2.5",
  resolution: "480p",
});
console.log(`Project ID: ${job.id}`);

const result = await client.v1.videoProjects.checkResult(
  { id: job.id },
  {
    waitForCompletion: true,
    downloadOutputs: true,
    downloadDirectory: ".",
    maxWaitSeconds: 600,
  }
);

if (result.status !== "complete" || !result.downloadedPaths?.length) {
  throw new Error(`Project ${job.id}: ${result.status}. No video saved. ${result.error?.message ?? ""}`);
}

console.log(`Saved: ${result.downloadedPaths[0]}`);
console.log(`Credits charged: ${result.creditsCharged}`);
```

If polling times out or the file does not save, [recover the video with the same project ID](https://docs.magichour.ai/get-started/starter-recipes.md#recover-a-result-without-generating-again). In Node.js, call `checkResult` with that ID again.

## Pricing

Image to Video pricing depends on the model, resolution, and duration you choose. You pay for the frames that render. The create response estimates `credits_charged`; read the completed job for the final cost.

For example, the five-second `ltx-2.5` request at `480p` without audio above uses 120 credits. See [model credit costs](https://docs.magichour.ai/api-reference/models.md#video-credit-costs) and the [worked budget example](https://docs.magichour.ai/integration/evaluating-media-apis.md#example-budget-a-five-second-product-clip) to compare funding options.

## Resolution Limits

Supported resolutions are 360p, 480p, 720p, 1080p, and 4k, depending on the model and your subscription tier. For example, `kling-3.0` supports 4k. If you omit both `resolution` and the legacy quality override, the default is `720p`. On the Free plan, leaving `model` unset or set to `default` uses `480p` instead. When you choose a model explicitly on Free, pass a supported resolution such as `480p` for `ltx-2.5`. See [Resolution Limits](https://docs.magichour.ai/billing/resolution-limits.md) for tier details.

> [!TIP]
>
> **Try this in our Google Colab Cookbook:** [Run this API with sample
> code](https://colab.research.google.com/drive/1NTHL_lr_s-qBJ-mSecSXPzRLi9_V5JiU?usp=sharing). Just
> add your API key.

## API Reference

> [card] [Image to Video API Reference](https://docs.magichour.ai/api-reference/video-projects/image-to-video.md)
>
> View full API specification

## Related Tools

> [card] [Product Video Recipe](https://docs.magichour.ai/get-started/starter-recipes.md)
>
> Generate one product clip, compare model costs, and plan a catalog workflow

> [card] [Text to Video](https://docs.magichour.ai/tools/video/text-to-video.md)
>
> Generate videos from text descriptions

> [card] [Animation](https://docs.magichour.ai/tools/video/animation.md)
>
> Create animated videos with motion effects


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.