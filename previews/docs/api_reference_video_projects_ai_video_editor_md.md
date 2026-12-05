> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# AI Video Editor

> Edit an existing video with a text prompt.

1. Set `assets.video_file_path` to a direct video URL or the `file_path` from [Generate Upload URLs](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).
2. Describe the edit in `style.prompt` and select the clip with `start_seconds` and `end_seconds`. The start time defaults to 0.
3. Use the returned `id` to [check the project](https://docs.magichour.ai/api-reference/video-projects/get-video-details) until its status is `complete`, then get the result from `downloads`.

Credits are charged when the job is queued (`credits_charged` in the response). Failed jobs are refunded.

See the [AI Video Editor](https://magichour.ai/products/ai-video-editor) for examples.



## OpenAPI

````yaml /api-reference/openapi.json post /v1/ai-video-editor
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
  /v1/ai-video-editor:
    post:
      tags:
        - Video Projects
      summary: AI Video Editor
      description: >-
        Edit an existing video with a text prompt.


        1. Set `assets.video_file_path` to a direct video URL or the `file_path`
        from [Generate Upload
        URLs](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).

        2. Describe the edit in `style.prompt` and select the clip with
        `start_seconds` and `end_seconds`. The start time defaults to 0.

        3. Use the returned `id` to [check the
        project](https://docs.magichour.ai/api-reference/video-projects/get-video-details)
        until its status is `complete`, then get the result from `downloads`.


        Credits are charged when the job is queued (`credits_charged` in the
        response). Failed jobs are refunded.


        See the [AI Video Editor](https://magichour.ai/products/ai-video-editor)
        for examples.
      operationId: aiVideoEditor.createVideo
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
                  example: My Video Editor video
                  default: Video Editor - dateTime
                start_seconds:
                  default: 0
                  type: number
                  minimum: 0
                  description: Start time of your clip (seconds). Must be ≥ 0.
                  format: float
                  example: 0
                end_seconds:
                  type: number
                  minimum: 0.1
                  description: >-
                    End time of your clip in seconds. Must be greater than
                    `start_seconds`. Allowed duration depends on model:
                    `gemini-omni-1.2`: 3-15s, `wan-3.0`: 2-15s, `ltx-2.5`:
                    0.5-60s (30s at 1080p), `kling-4.0`: 3-30s.
                  format: float
                  example: 5
                model:
                  type: string
                  enum:
                    - gemini-omni-1.1
                    - gemini-omni-1.2
                    - wan-3.0
                    - ltx-2.5
                    - kling-4.0
                    - gemini-omni
                    - ltx-2.3
                  description: >-
                    The AI model to use for video editing. Defaults to `ltx-2.5`
                    on free tiers and `gemini-omni-1.2` on paid tiers.


                    * `gemini-omni-1.2`: Best for precise clips up to 15s,
                    references, and high-resolution output. Requires a paid
                    tier.

                    * `wan-3.0`: High-quality video with native audio, long
                    clips, and end-frame control. Requires a paid tier.

                    * `ltx-2.5`: Fastest for general scenes, long clips, audio,
                    and rapid iteration.

                    * `kling-4.0`: Create cinematic videos with image and video
                    references and optional audio. Requires a paid tier.
                  example: ltx-2.5
                resolution:
                  type: string
                  enum:
                    - 360p
                    - 480p
                    - 720p
                    - 1080p
                    - 4k
                  description: >-
                    Output resolution. Defaults to `480p` for free tier and
                    `720p` for paid. Supported per model: `gemini-omni-1.2`:
                    360p, 720p, 1080p, 4k; `wan-3.0`: 480p, 720p, 1080p;
                    `ltx-2.5`: 480p, 720p, 1080p; `kling-4.0`: 720p, 1080p.
                  example: 480p
                style:
                  type: object
                  properties:
                    prompt:
                      type: string
                      minLength: 1
                      description: The prompt used to edit the video.
                      example: Change the car color to blue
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
                  minItems: 0
                  maxItems: 10
                  description: >-
                    Name references without @ and refer to them as @name in
                    style.prompt. Names must be unique, ignoring case. Maximum
                    10 references total. Omit for no references.


                    Reference images for gemini-omni-1.2, wan-3.0, kling-4.0.
                assets:
                  type: object
                  properties:
                    video_file_path:
                      type: string
                      minLength: 1
                      description: >
                        The video to edit. This value is either

                        - a direct URL to the file. The URL path must end in a
                        supported file extension.

                        - `file_path` field from the response of the [upload
                        urls
                        API](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).


                        See the [file upload
                        guide](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls#input-file)
                        for details.
                      example: api-assets/id/1234.mp4
                  required:
                    - video_file_path
                  description: Provide the assets for video editing.
              required:
                - end_seconds
                - style
                - assets
              example:
                name: My Video Editor video
                start_seconds: 0
                end_seconds: 5
                model: ltx-2.5
                resolution: 480p
                style:
                  prompt: Change the car color to blue
                assets:
                  video_file_path: api-assets/id/1234.mp4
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
            res = client.v1.ai_video_editor.generate(
                assets={"video_file_path": "/path/to/1234.mp4"},
                end_seconds=5.0,
                style={"prompt": "Change the car color to blue"},
                model="ltx-2.5",
                name="My Video Editor video",
                resolution="480p",
                start_seconds=0.0,
                wait_for_completion=True,
                download_outputs=True,
                download_directory="."
            )
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.aiVideoEditor.generate(
              {
                assets: { videoFilePath: "/path/to/1234.mp4" },
                endSeconds: 5.0,
                name: "My Video Editor video",
                startSeconds: 0.0,
                style: { prompt: "Change the car color to blue" },
              },
              {
                waitForCompletion: true,
                downloadOutputs: true,
                downloadDirectory: ".",
              },
            );
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\tnullable \"github.com/magichourhq/magic-hour-go/nullable\"\n\tai_video_editor \"github.com/magichourhq/magic-hour-go/resources/v1/ai_video_editor\"\n\ttypes \"github.com/magichourhq/magic-hour-go/types\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.AiVideoEditor.Create(ai_video_editor.CreateRequest{\n\t\tAssets: types.V1AiVideoEditorCreateBodyAssets{\n\t\t\tVideoFilePath: \"api-assets/id/1234.mp4\",\n\t\t},\n\t\tEndSeconds:   5.0,\n\t\tModel:        nullable.NewValue(types.V1AiVideoEditorCreateBodyModelEnumLtx25),\n\t\tName:         nullable.NewValue(\"My Video Editor video\"),\n\t\tResolution:   nullable.NewValue(types.V1AiVideoEditorCreateBodyResolutionEnum480p),\n\t\tStartSeconds: nullable.NewValue(0.0),\n\t\tStyle: types.V1AiVideoEditorCreateBodyStyle{\n\t\t\tPrompt: \"Change the car color to blue\",\n\t\t},\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .ai_video_editor()
                .create(magic_hour::resources::v1::ai_video_editor::CreateRequest {
                    assets: magic_hour::models::V1AiVideoEditorCreateBodyAssets {
                        video_file_path: "api-assets/id/1234.mp4".to_string(),
                    },
                    end_seconds: 5.0,
                    model: Some(magic_hour::models::V1AiVideoEditorCreateBodyModelEnum::Ltx25),
                    name: Some("My Video Editor video".to_string()),
                    resolution: Some(
                        magic_hour::models::V1AiVideoEditorCreateBodyResolutionEnum::Enum480p,
                    ),
                    start_seconds: Some(0.0),
                    style: magic_hour::models::V1AiVideoEditorCreateBodyStyle {
                        prompt: "Change the car color to blue".to_string(),
                    },
                    ..Default::default()
                })
                .await;
        - lang: curl
          source: |-
            curl --request POST \
                 --url https://api.magichour.ai/v1/ai-video-editor \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY" \
                 --header 'content-type: application/json' \
                 --data '
            {
              "name": "My Video Editor video",
              "start_seconds": 0,
              "end_seconds": 5,
              "model": "ltx-2.5",
              "resolution": "480p",
              "style": {
                "prompt": "Change the car color to blue"
              },
              "assets": {
                "video_file_path": "api-assets/id/1234.mp4"
              }
            }
            '
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/ai-video-editor",
              CURLOPT_RETURNTRANSFER => true,
              CURLOPT_ENCODING => "",
              CURLOPT_MAXREDIRS => 10,
              CURLOPT_TIMEOUT => 30,
              CURLOPT_HTTP_VERSION => CURL_HTTP_VERSION_1_1,
              CURLOPT_CUSTOMREQUEST => "POST",
              CURLOPT_POSTFIELDS => json_encode([
                'name' => 'My Video Editor video',
                'start_seconds' => 0,
                'end_seconds' => 5,
                'model' => 'ltx-2.5',
                'resolution' => '480p',
                'style' => [
                    'prompt' => 'Change the car color to blue'
                ],
                'assets' => [
                    'video_file_path' => 'api-assets/id/1234.mp4'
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
            Unirest.post("https://api.magichour.ai/v1/ai-video-editor")
              .header("accept", "application/json")
              .header("content-type", "application/json")
              .header("authorization", "Bearer <token>")
              .body("{\"name\":\"My Video Editor video\",\"start_seconds\":0,\"end_seconds\":5,\"model\":\"ltx-2.5\",\"resolution\":\"480p\",\"style\":{\"prompt\":\"Change the car color to blue\"},\"assets\":{\"video_file_path\":\"api-assets/id/1234.mp4\"}}")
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