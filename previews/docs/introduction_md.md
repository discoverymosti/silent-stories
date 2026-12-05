> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Magic Hour API Documentation

> Generate and edit images and video, and create speech and music with the Magic Hour API.

## Get Started

[Generate your first image in the API Playground](https://magichour.ai/developer?tab=playground\&tool=ai-image-generator\&ref=docs-introduction-playground\&utm_source=docs\&utm_medium=referral\&utm_campaign=introduction) after signing in.

> [card] [API quickstart](https://docs.magichour.ai/get-started/quick-start.md)
>
> Generate and download your first image.

> [card] [MCP setup guide](https://docs.magichour.ai/integration/model-context-protocol.md)
>
> Connect Magic Hour to Claude, ChatGPT, or Codex.

[Create an API key](https://magichour.ai/developer?tab=api-keys\&ref=docs-introduction\&utm_source=docs\&utm_medium=referral\&utm_campaign=introduction),
check [API pricing](https://docs.magichour.ai/billing/overview.md), or [evaluate API providers on your own media](https://docs.magichour.ai/integration/evaluating-media-apis.md).

## Choose how to use Magic Hour

Magic Hour supports three ways to create, depending on how much control and automation you need:

**🌐 Web App ([magichour.ai](https://magichour.ai/?utm_source=docs\&utm_medium=referral\&utm_campaign=introduction)):**

* Full suite of 100+ AI tools and features
* User-friendly interface with templates and presets
* New features launch here first
* Perfect for creators and individual use

**⚡ API**

* Send generation requests to `https://api.magichour.ai`
* Core popular tools available programmatically
* Built for developers and applications
* Supported models and parameters documented in the API reference
* Features added after web app validation

**🤖 MCP ([setup guide](https://docs.magichour.ai/integration/model-context-protocol.md)):**

* Connect your AI assistant to `https://mcp.magichour.ai/` to call Magic Hour's API-backed tools
* Accepts natural-language requests for images, video, and music
* Includes helpers for uploads, asynchronous jobs, and completed downloads
* Uses the same account credits as the API. ChatGPT and Claude can connect by signing in.
  Clients that use bearer authentication need a Magic Hour API key.

> [!NOTE]
>
> **Shared Dashboard:** All API-generated content automatically appears in your [magichour.ai
> dashboard](https://magichour.ai/my-library?utm_source=docs\&utm_medium=referral\&utm_campaign=introduction),
> where you can view, manage, and share your creations.

> [card] [API Reference](https://docs.magichour.ai/api-reference/overview.md)
>
> All endpoints in one place.

> [card] [Pricing & Billing](https://docs.magichour.ai/billing/overview.md)
>
> Costs, plans, and credit usage.

> [card] [Integration Guide](https://docs.magichour.ai/integration/overview.md)
>
> Lifecycle, polling, and webhooks.

Prefer a notebook? Use the [Colab cookbook](https://docs.magichour.ai/get-started/cookbook.md).

> [card] [Video Tools](https://docs.magichour.ai/tools/video-tools.md)
>
> Generation, editing, audio visualization, and transformation.

> [card] [Image Tools](https://docs.magichour.ai/tools/image-tools.md)
>
> Generation, editing, enhancement, and subject replacement.

> [card] [Audio Tools](https://docs.magichour.ai/tools/audio-tools.md)
>
> Music generation, voice generation, and voice cloning.

[Watch the Magic Hour demo](https://d28dkohlqf5vwj.cloudfront.net/landing/landing-page-sizzle-reel.mp4).

**Available via API:**

**🎥 Video Tools:**

* **[AI UGC Ad Generator](https://docs.magichour.ai/api-reference/video-projects/ai-ugc-ad-generator.md)** - Create a spoken video from a prepared image and script
* **[AI Video Translator](https://docs.magichour.ai/api-reference/video-projects/ai-video-translator.md)** - Translate speech in an existing video
* **[AI Video Upscaler](https://docs.magichour.ai/api-reference/video-projects/ai-video-upscaler.md)** - Increase video resolution
* **AI Video Editor** - Edit videos using natural-language prompts
* **Face Swap Video** - Replace faces in videos with realistic results
* **AI Talking Photo** - Make still photos speak with any audio
* **Animation** - Create smooth stop-motion style animations
* **Audio-to-Video** - Generate video from audio and optional visual guidance
* **Auto Subtitle Generator** - Add accurate subtitles to videos
* **Character Replace** - Replace a person in a video with a reference character
* **Image-to-Video** - Animate static images into dynamic videos
* **Lip Sync** - Sync audio with video lip movements
* **Video-to-Video** - Apply style transfers to existing videos
* **Text-to-Video** - Generate videos from text descriptions

**🖼️ Image Tools:**

* **AI Image Generator** - Create images from text descriptions
* **Body Swap** - Place a person into a different scene
* **Face Swap Photo** - Swap faces in static images
* **AI Clothes Changer** - Try on different outfits virtually
* **AI Face Editor** - Edit facial features with precision
* **AI GIF Generator** - Create animated GIFs from text
* **Head Swap** - Replace a full head while preserving the body and scene
* **AI Image Editor** - Edit images with text prompts
* **AI Headshot Generator** - Create professional headshots
* **AI Image Upscaler** - Enhance image resolution and quality
* **AI Meme Generator** - Generate memes with AI
* **AI QR Code Generator** - Create artistic QR codes
* **Image Background Remover** - Remove backgrounds instantly
* **Photo Colorizer** - Add color to black and white photos

**🎤 Audio Tools:**

* **[AI Music Generator](https://docs.magichour.ai/api-reference/audio-projects/ai-music-generator.md)** - Generate music from a description, with optional lyrics or instrumental output
* **AI Voice Generator** - Generate speech from text with a supported preset voice
* **AI Voice Cloner** - Clone a voice from an audio sample and generate speech with it

**Why choose the API:**

* **Scalable integration** - Build AI features into your applications
* **Async workflow support** - Submit jobs, monitor completion, and receive results with polling or webhooks
* **Flexible pricing** - Use [subscriptions or one-time credit packs](https://docs.magichour.ai/billing/overview.md), with
  Auto Reload to top up automatically
* **Developer friendly** - RESTful API with SDKs for Python, Node.js, Go, and Rust

Magic Hour handles the AI models, scaling, and infrastructure so you can focus on building your application.


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.