> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Text-to-Video

> Generate a video from a text prompt. A prompt-only request needs `style.prompt` and `end_seconds`. Some models also support media `references`.

Use the returned `id` to [check the project](https://docs.magichour.ai/api-reference/video-projects/get-video-details) until its status is `complete`, then get the result from `downloads`.

Credits are charged when the job is queued (`credits_charged` in the response). Failed jobs are refunded.

See [Text-to-Video](https://magichour.ai/products/text-to-video) for examples.



## OpenAPI

````yaml /api-reference/openapi.json post /v1/text-to-video
openapi: 3.0.2
info:
  title: Magic Hour API
  version: beta
  description: >

    Magic Hour provides a REST API (beta) for generating and editing video,
    images, and audio using AI.


    Webhook documentation can be found
    [here](https://docs.magichour.ai/webhook-reference).


    If you have any questions, please reach out to us via
    [discord](https://discord.gg/JX5rgsZaJp).


    # Authentication


    Every request requires an API key.


    To get started, first generate your API key
    [here](https://magichour.ai/developer?tab=api-keys&utm_source=docs&utm_medium=referral&utm_campaign=api-reference).


    Then, add the `Authorization` header to the request.


    | Key | Value |

    |-|-|

    | Authorization | Bearer mhk_live_apikey |


    > **Warning**: API generation and editing requests consume account credits.
    Cost varies by tool, model, and settings; see [API
    pricing](https://magichour.ai/api#api-cost-calculator).
  termsOfService: https://magichour.ai/terms-of-service
servers:
  - url: https://api.magichour.ai
security: []
tags:
  - name: Video Projects
    description: API related to video projects
  - name: Image Projects
    description: API related to image projects
  - name: Audio Projects
    description: API related to audio projects
  - name: Files
    description: API related to uploading and reusing assets
  - name: Account
    description: API related to the account that owns the API key
paths:
  /v1/text-to-video:
    post:
      tags:
        - Video Projects
      summary: Text-to-Video
      description: >-
        Generate a video from a text prompt. A prompt-only request needs
        `style.prompt` and `end_seconds`. Some models also support media
        `references`.


        Use the returned `id` to [check the
        project](https://docs.magichour.ai/api-reference/video-projects/get-video-details)
        until its status is `complete`, then get the result from `downloads`.


        Credits are charged when the job is queued (`credits_charged` in the
        response). Failed jobs are refunded.


        See [Text-to-Video](https://magichour.ai/products/text-to-video) for
        examples.
      operationId: textToVideo.createVideo
      parameters:
        - name: Idempotency-Key
          in: header
          schema:
            type: string
            description: >-
              A unique string for this request, such as a UUID. Sending the same
              key again within 24 hours returns the original project instead of
              creating and charging for a new one. A key applies across all
              video, image, and audio endpoints on your account, so use a new
              key for every project.
            example: 5f3c1b9e-8a41-4a0e-9d3e-2f6a1c7b9e10
      requestBody:
        required: true
        description: Body
        content:
          application/json:
            schema:
              type: object
              properties:
                name:
                  type: string
                  description: Give your video a custom name for easy identification.
                  example: My Text To Video video
                  default: Text To Video - dateTime
                end_seconds:
                  type: number
                  minimum: 1
                  maximum: 60
                  description: >
                    The total duration of the output video in seconds. Supported
                    durations depend on the chosen model:


                    * **`gemini-omni-1.2`**: any integer from 3 to 15

                    * **`kling-2.6`**: 5, 10

                    * **`kling-3.0`**: any integer from 3 to 15

                    * **`kling-4.0`**: any integer from 3 to 30

                    * **`ltx-2.5`**: any integer from 1 to 60

                    * **`minimax-h3`**: any integer from 1 to 30

                    * **`seedance-1.5`**: any integer from 4 to 12

                    * **`seedance-2.0`**: any integer from 4 to 15

                    * **`seedance-2.0-fast`**: any integer from 4 to 15

                    * **`seedance-2.0-mini`**: any integer from 4 to 15

                    * **`seedance-2.5`**: any integer from 4 to 30

                    * **`veo3.1`**: 4, 6, 8, 16, 24, 32, 40, 48, 56

                    * **`veo3.1-lite`**: 4, 6, 8, 16, 24, 32, 40, 48, 56

                    * **`wan-2.2`**: 3, 4, 5, 6, 7, 8, 9, 10, 15

                    * **`wan-3.0`**: any integer from 2 to 30
                  format: float
                  example: 5
                aspect_ratio:
                  type: string
                  enum:
                    - '16:9'
                    - '9:16'
                    - '1:1'
                  description: |
                    Determines the aspect ratio of the output video.

                    * **`gemini-omni-1.2`**: Supports 16:9, 9:16.
                    * **`kling-2.6`**: Supports 9:16, 16:9, 1:1.
                    * **`kling-3.0`**: Supports 9:16, 16:9, 1:1.
                    * **`kling-4.0`**: Supports 9:16, 16:9, 1:1.
                    * **`ltx-2.5`**: Supports 9:16, 16:9, 1:1.
                    * **`minimax-h3`**: Supports 16:9, 9:16, 1:1.
                    * **`seedance-1.5`**: Supports 9:16, 16:9, 1:1.
                    * **`seedance-2.0`**: Supports 9:16, 16:9, 1:1.
                    * **`seedance-2.0-fast`**: Supports 9:16, 16:9, 1:1.
                    * **`seedance-2.0-mini`**: Supports 9:16, 16:9, 1:1.
                    * **`seedance-2.5`**: Supports 9:16, 16:9, 1:1.
                    * **`veo3.1`**: Supports 9:16, 16:9.
                    * **`veo3.1-lite`**: Supports 9:16, 16:9.
                    * **`wan-2.2`**: Supports 9:16, 16:9, 1:1.
                    * **`wan-3.0`**: Supports 16:9, 9:16, 1:1.
                  example: '16:9'
                resolution:
                  type: string
                  enum:
                    - 360p
                    - 480p
                    - 720p
                    - 1080p
                    - 4k
                  example: 480p
                  description: >
                    Controls the output video resolution. With no resolution or
                    legacy quality override, Free requests use `480p` when
                    `model` is omitted or set to `default`. Other requests
                    default to `720p`.

                    When you choose a specific model on Free, pass `480p`
                    explicitly for a model that supports it.


                    * **`gemini-omni-1.2`**: Supports 360p, 720p, 1080p, 4k.

                    * **`kling-2.6`**: Supports 720p, 1080p.

                    * **`kling-3.0`**: Supports 720p, 1080p, 4k.

                    * **`kling-4.0`**: Supports 720p, 1080p.

                    * **`ltx-2.5`**: Supports 480p, 720p, 1080p.

                    * **`minimax-h3`**: Supports 480p, 720p, 1080p.

                    * **`seedance-1.5`**: Supports 480p, 720p, 1080p.

                    * **`seedance-2.0`**: Supports 480p, 720p, 1080p, 4k.

                    * **`seedance-2.0-fast`**: Supports 480p, 720p.

                    * **`seedance-2.0-mini`**: Supports 480p, 720p.

                    * **`seedance-2.5`**: Supports 480p, 720p, 1080p, 4k.

                    * **`veo3.1`**: Supports 720p, 1080p.

                    * **`veo3.1-lite`**: Supports 720p, 1080p.

                    * **`wan-2.2`**: Supports 480p, 720p, 1080p.

                    * **`wan-3.0`**: Supports 480p, 720p, 1080p.
                model:
                  default: default
                  type: string
                  enum:
                    - default
                    - minimax-h3
                    - kling-4.0
                    - kling-3.0
                    - ltx-2.5
                    - wan-2.2
                    - seedance-2.5
                    - wan-3.0
                    - seedance-2.0-mini
                    - veo3.1
                    - veo3.1-lite
                    - seedance-2.0
                    - kling-2.6
                    - gemini-omni-1.2
                    - gemini-omni-1.1
                    - seedance-2.0-fast
                    - seedance-1.5
                    - sora-2
                    - ltx-2.3
                    - ltx-2
                    - kling-2.5
                    - kling-1.6
                    - seedance
                    - kling-2.5-audio
                    - veo3.1-audio
                  description: >-
                    The AI model to use for video generation.


                    * `default`: automatically selects a model based on
                    subscription tier, resolution and duration.

                    * `gemini-omni-1.2`: Best for precise clips up to 15s,
                    references, and high-resolution output.

                    * `kling-2.6`: Best for action, motion blur, and controlled
                    camera moves.

                    * `kling-3.0`: Best for cinematic stories, references, and
                    optional audio.

                    * `kling-4.0`: Create cinematic videos with image and video
                    references and optional audio.

                    * `ltx-2.5`: Fastest for general scenes, long clips, audio,
                    and rapid iteration.

                    * `minimax-h3`: Great for reference-driven clips with native
                    audio and longer durations.

                    * `seedance-1.5`: Best for smooth, consistent motion with an
                    end frame.

                    * `seedance-2.0`: Best for reference-led clips with precise
                    subject control.

                    * `seedance-2.0-fast`: Fast reference-led clips with
                    consistent motion and audio.

                    * `seedance-2.0-mini`: Faster reference-led clips with
                    consistent motion and audio.

                    * `seedance-2.5`: Best for premium realism, detail, and
                    natural motion.

                    * `veo3.1`: Best for romantic interactions and expressive
                    action, with realistic detail.

                    * `veo3.1-lite`: Balanced realism and audio at a lower cost
                    than Veo 3.1.

                    * `wan-2.2`: Best for physical motion, action, and camera
                    movement.

                    * `wan-3.0`: High-quality video with native audio, long
                    clips, and end-frame control.


                    The legacy value `sora-2` runs `minimax-h3` and uses that
                    model's limits and credit rates.


                    If you specify the deprecated model value that includes the
                    `-audio` suffix, this will be the same as included `audio`
                    as `true`.
                  example: ltx-2.5
                audio:
                  type: boolean
                  description: >
                    Whether to include audio in the video. Defaults to `false`
                    if not specified.


                    Audio support varies by model:

                    * **`gemini-omni-1.2`**: Toggle-able: no additional credits
                    for audio

                    * **`kling-2.6`**: Not supported

                    * **`kling-3.0`**: Toggle-able: audio adds extra credits
                    when enabled

                    * **`kling-4.0`**: Toggle-able: no additional credits for
                    audio

                    * **`ltx-2.5`**: Toggle-able: no additional credits for
                    audio

                    * **`minimax-h3`**: Toggle-able: no additional credits for
                    audio

                    * **`seedance-1.5`**: Toggle-able: audio adds extra credits
                    when enabled

                    * **`seedance-2.0`**: Toggle-able: no additional credits for
                    audio

                    * **`seedance-2.0-fast`**: Toggle-able: no additional
                    credits for audio

                    * **`seedance-2.0-mini`**: Toggle-able: no additional
                    credits for audio

                    * **`seedance-2.5`**: Toggle-able: no additional credits for
                    audio

                    * **`veo3.1`**: Toggle-able: audio adds extra credits when
                    enabled

                    * **`veo3.1-lite`**: Toggle-able: audio adds extra credits
                    when enabled

                    * **`wan-2.2`**: Not supported

                    * **`wan-3.0`**: Toggle-able: no additional credits for
                    audio
                  example: true
                style:
                  type: object
                  properties:
                    prompt:
                      type: string
                      minLength: 1
                      example: a dog running
                      description: >-
                        The prompt used for the video. Maximum length depends on
                        the model that runs, in characters:


                        * **`gemini-omni-1.2`**: 4000 characters.

                        * **`kling-2.6`**: 2500 characters.

                        * **`kling-3.0`**: 2500 characters.

                        * **`kling-4.0`**: 10000 characters.

                        * **`ltx-2.5`**: 4000 characters.

                        * **`minimax-h3`**: 20000 characters.

                        * **`seedance-1.5`**: 10000 characters.

                        * **`seedance-2.0`**: 10000 characters.

                        * **`seedance-2.0-fast`**: 10000 characters.

                        * **`seedance-2.0-mini`**: 10000 characters.

                        * **`seedance-2.5`**: 10000 characters.

                        * **`veo3.1`**: 2500 characters.

                        * **`veo3.1-lite`**: 2500 characters.

                        * **`wan-2.2`**: 10000 characters.

                        * **`wan-3.0`**: 10000 characters.


                        For `default`, the limit of the automatically selected
                        model applies. Selection depends on subscription tier,
                        resolution and duration. Specify an explicit model to
                        use a known prompt limit. Prompts exceeding the
                        effective model's limit are rejected, not truncated.
                  required:
                    - prompt
                references:
                  type: array
                  items:
                    type: object
                    properties:
                      name:
                        type: string
                        pattern: ^[A-Za-z][\w-]*$
                        example: hero
                      file_path:
                        type: string
                        minLength: 1
                        description: >
                          This value is either

                          - a direct URL to the file. The URL path must end in a
                          supported file extension.

                          - `file_path` field from the response of the [upload
                          urls
                          API](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).


                          See the [file upload
                          guide](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls#input-file)
                          for details.
                        example: api-assets/id/1234.png
                    required:
                      - name
                      - file_path
                  minItems: 1
                  maxItems: 50
                  description: >-
                    Name references without @ and refer to them as @name in
                    style.prompt. Names must be unique, ignoring case. Maximum
                    50 references total. Omit for no references.


                    Reference media for video generation.


                    Supported models and reference media:

                    * **`gemini-omni-1.2`**: Supports images, videos. Up to 10
                    references.

                    * **`kling-3.0`**: Supports images, videos. Up to 10
                    references.

                    * **`kling-4.0`**: Supports images, videos. Up to 10
                    references.

                    * **`minimax-h3`**: Supports images, videos, audio. Up to 10
                    references. Video references must be 2–15 seconds each and
                    15 seconds combined, and are used in full. Audio references
                    must be 2–15 seconds each and are used in full.

                    * **`seedance-2.0`**: Supports images, videos, audio. Up to
                    10 references.

                    * **`seedance-2.0-fast`**: Supports images, videos, audio.
                    Up to 10 references.

                    * **`seedance-2.0-mini`**: Supports images, videos, audio.
                    Up to 10 references.

                    * **`seedance-2.5`**: Supports images, videos, audio. Up to
                    50 references. Maximum 30 images, 10 videos and 10 audio
                    references. The worker trims video references to 30 seconds
                    combined and audio references to 30 seconds combined. Audio
                    references require an image or video reference.

                    * **`veo3.1`**: Supports images. Up to 3 references.
                    Requires `end_seconds` of 8.

                    * **`wan-3.0`**: Supports images, videos, audio. Up to 10
                    references.
              required:
                - end_seconds
                - style
              example:
                end_seconds: 5
                aspect_ratio: '16:9'
                model: ltx-2.5
                resolution: 480p
                style:
                  prompt: a dog running
      responses:
        '200':
          description: Success
          content:
            application/json:
              schema:
                type: object
                properties:
                  id:
                    type: string
                    example: cuid-example
                    description: >-
                      Unique ID of the video. Use it with the [Get video Project
                      API](https://docs.magichour.ai/api-reference/video-projects/get-video-details)
                      to fetch status and downloads.
                  credits_charged:
                    type: integer
                    description: >-
                      The amount of credits deducted from your account to
                      generate the video. If the status is not 'complete', this
                      value is an estimate and may be adjusted upon completion
                      based on the actual FPS of the output video. 


                      If video generation fails, credits will be refunded, and
                      this field will be updated to include the refund.
                    example: 450
                required:
                  - id
                  - credits_charged
                description: Success
        '400':
          description: Invalid Request
          content:
            application/json:
              schema:
                type: object
                required:
                  - code
                  - message
                properties:
                  code:
                    type: string
                    enum:
                      - invalid_request
                    description: >-
                      Machine-readable error code.


                      - `invalid_request`: Fix request syntax or validation
                      errors before retrying.
                  message:
                    type: string
                    description: Human-readable error message.
        '401':
          description: Unauthorized
          content:
            application/json:
              schema:
                type: object
                required:
                  - code
                  - message
                properties:
                  code:
                    type: string
                    enum:
                      - unauthorized
                    description: |-
                      Machine-readable error code.

                      - `unauthorized`: Provide a valid API key before retrying.
                  message:
                    type: string
                    description: Human-readable error message.
        '402':
          description: Payment Required
          content:
            application/json:
              schema:
                type: object
                required:
                  - code
                  - message
                properties:
                  code:
                    type: string
                    enum:
                      - insufficient_credits
                      - subscription_required
                      - plan_upgrade_required
                    description: >-
                      Machine-readable error code.


                      - `insufficient_credits`: Purchase credits before
                      retrying.


                      - `subscription_required`: Start a subscription before
                      retrying.


                      - `plan_upgrade_required`: Upgrade the subscription plan
                      before retrying.
                  message:
                    type: string
                    description: Human-readable error message.
                  credit_shortfall:
                    type: number
                    description: >-
                      Credits missing from the account balance for this request.
                      Only present for `insufficient_credits`.
                  credits_available:
                    type: number
                    description: >-
                      Account balance when the request was checked. Only present
                      for `insufficient_credits`.
                  credits_required:
                    type: number
                    description: >-
                      Credits the request costs. Resubmit the same request once
                      the account balance from `GET /v1/account` reaches this.
                      Only present for `insufficient_credits`.
                  next_action:
                    type: object
                    required:
                      - type
                      - reason
                    description: >-
                      What the account owner can do about the rejection, when
                      the API knows more than the error code says. Currently
                      only present for `insufficient_credits` on image-to-video
                      requests from an account with Auto Reload on.
                      `check_balance`: a refill is processing; resubmit the same
                      request once the account balance covers it.
                    properties:
                      type:
                        type: string
                        enum:
                          - check_balance
                          - update_payment_method
                          - buy_credits
                      reason:
                        type: string
                        enum:
                          - auto_reload_pending
                          - payment_failed
                          - spending_limit_reached
        '404':
          description: Not Found
          content:
            application/json:
              schema:
                type: object
                required:
                  - code
                  - message
                properties:
                  code:
                    type: string
                    enum:
                      - not_found
                    description: |-
                      Machine-readable error code.

                      - `not_found`: Check the route or resource identifier.
                  message:
                    type: string
                    description: Human-readable error message.
        '422':
          description: Unprocessable Entity
          content:
            application/json:
              schema:
                type: object
                required:
                  - code
                  - message
                properties:
                  code:
                    type: string
                    enum:
                      - unprocessable_entity
                    description: >-
                      Machine-readable error code.


                      - `unprocessable_entity`: Change the request values before
                      retrying.
                  message:
                    type: string
                    description: Human-readable error message.
        '500':
          description: Internal Server Error
          content:
            application/json:
              schema:
                type: object
                required:
                  - code
                  - message
                properties:
                  code:
                    type: string
                    enum:
                      - internal_server_error
                    description: >-
                      Machine-readable error code.


                      - `internal_server_error`: Retry later or contact support
                      if the error continues.
                  message:
                    type: string
                    description: Human-readable error message.
      security:
        - bearerAuth: []
      x-codeSamples:
        - lang: python
          source: |-
            from magic_hour import Client
            from os import getenv

            client = Client(token=getenv("MAGIC_HOUR_API_KEY"))
            res = client.v1.text_to_video.generate(
                end_seconds=5.0,
                style={"prompt": "a dog running"},
                aspect_ratio="16:9",
                audio=True,
                model="ltx-2.5",
                name="My Text To Video video",
                resolution="480p",
                wait_for_completion=True,
                download_outputs=True,
                download_directory="."
            )
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.textToVideo.generate(
              {
                aspectRatio: "16:9",
                endSeconds: 5.0,
                name: "Text To Video video",
                resolution: "480p",
                style: { prompt: "a dog running" },
              },
              {
                waitForCompletion: true,
                downloadOutputs: true,
                downloadDirectory: ".",
              },
            );
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\tnullable \"github.com/magichourhq/magic-hour-go/nullable\"\n\ttext_to_video \"github.com/magichourhq/magic-hour-go/resources/v1/text_to_video\"\n\ttypes \"github.com/magichourhq/magic-hour-go/types\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.TextToVideo.Create(text_to_video.CreateRequest{\n\t\tAspectRatio: nullable.NewValue(types.V1TextToVideoCreateBodyAspectRatioEnum169),\n\t\tAudio:       nullable.NewValue(true),\n\t\tEndSeconds:  5.0,\n\t\tModel:       nullable.NewValue(types.V1TextToVideoCreateBodyModelEnumLtx25),\n\t\tName:        nullable.NewValue(\"My Text To Video video\"),\n\t\tResolution:  nullable.NewValue(types.V1TextToVideoCreateBodyResolutionEnum480p),\n\t\tStyle: types.V1TextToVideoCreateBodyStyle{\n\t\t\tPrompt: \"a dog running\",\n\t\t},\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .text_to_video()
                .create(magic_hour::resources::v1::text_to_video::CreateRequest {
                    aspect_ratio: Some(
                        magic_hour::models::V1TextToVideoCreateBodyAspectRatioEnum::Enum169,
                    ),
                    audio: Some(true),
                    end_seconds: 5.0,
                    model: Some(magic_hour::models::V1TextToVideoCreateBodyModelEnum::Ltx25),
                    name: Some("My Text To Video video".to_string()),
                    resolution: Some(
                        magic_hour::models::V1TextToVideoCreateBodyResolutionEnum::Enum480p,
                    ),
                    style: magic_hour::models::V1TextToVideoCreateBodyStyle {
                        prompt: "a dog running".to_string(),
                        ..Default::default()
                    },
                    ..Default::default()
                })
                .await;
        - lang: curl
          source: |-
            curl --request POST \
                 --url https://api.magichour.ai/v1/text-to-video \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY" \
                 --header 'content-type: application/json' \
                 --data '
            {
              "end_seconds": 5,
              "aspect_ratio": "16:9",
              "model": "ltx-2.5",
              "resolution": "480p",
              "style": {
                "prompt": "a dog running"
              }
            }
            '
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/text-to-video",
              CURLOPT_RETURNTRANSFER => true,
              CURLOPT_ENCODING => "",
              CURLOPT_MAXREDIRS => 10,
              CURLOPT_TIMEOUT => 30,
              CURLOPT_HTTP_VERSION => CURL_HTTP_VERSION_1_1,
              CURLOPT_CUSTOMREQUEST => "POST",
              CURLOPT_POSTFIELDS => json_encode([
                'end_seconds' => 5,
                'aspect_ratio' => '16:9',
                'model' => 'ltx-2.5',
                'resolution' => '480p',
                'style' => [
                    'prompt' => 'a dog running'
                ]
              ]),
              CURLOPT_HTTPHEADER => [
                "accept: application/json",
                "authorization: Bearer <token>",
                "content-type: application/json"
              ],
            ]);

            $response = curl_exec($curl);
            $err = curl_error($curl);

            curl_close($curl);

            if ($err) {
              echo "cURL Error #:" . $err;
            } else {
              echo $response;
            }
        - lang: java
          source: >-
            HttpResponse<String> response =
            Unirest.post("https://api.magichour.ai/v1/text-to-video")
              .header("accept", "application/json")
              .header("content-type", "application/json")
              .header("authorization", "Bearer <token>")
              .body("{\"end_seconds\":5,\"aspect_ratio\":\"16:9\",\"model\":\"ltx-2.5\",\"resolution\":\"480p\",\"style\":{\"prompt\":\"a dog running\"}}")
              .asString();
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      description: >-
        Bearer authentication header of the form `Bearer <api_key>`, where
        `<api_key>` is your API key. To get your API key, go to [Developer
        Hub](https://magichour.ai/developer?tab=api-keys&utm_source=docs&utm_medium=referral&utm_campaign=api-reference)
        and click "Create new API Key".

````

This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.