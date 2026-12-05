> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Lip Sync

> Match the lip movements in existing speaker footage to supplied replacement audio while retaining the source scene and performance. Supply assets.audio_file_path, assets.video_source, the matching video_file_path or youtube_url, and start_seconds/end_seconds. For a still portrait and recording, use AI Talking Photo. To translate the source speech while preserving the speaker's voice and synchronizing lips in one job, use AI Video Translator instead. Costs credits and returns a project ID; poll GET /v1/video-projects/{id} for status and downloads. Read the parameter definitions for generation-mode, source-video and plan constraints, then review mouth timing and complete speech in the result.



## OpenAPI

````yaml /api-reference/openapi.json post /v1/lip-sync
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
  /v1/lip-sync:
    post:
      tags:
        - Video Projects
      summary: Lip Sync
      description: >-
        Match the lip movements in existing speaker footage to supplied
        replacement audio while retaining the source scene and performance.
        Supply assets.audio_file_path, assets.video_source, the matching
        video_file_path or youtube_url, and start_seconds/end_seconds. For a
        still portrait and recording, use AI Talking Photo. To translate the
        source speech while preserving the speaker's voice and synchronizing
        lips in one job, use AI Video Translator instead. Costs credits and
        returns a project ID; poll GET /v1/video-projects/{id} for status and
        downloads. Read the parameter definitions for generation-mode,
        source-video and plan constraints, then review mouth timing and complete
        speech in the result.
      operationId: lipSync.createVideo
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
                  example: My Lip Sync video
                  default: Lip Sync - dateTime
                start_seconds:
                  type: number
                  minimum: 0
                  description: Start time of your clip (seconds). Must be ≥ 0.
                  format: float
                  example: 0
                end_seconds:
                  type: number
                  minimum: 0.1
                  description: >-
                    End time of your clip (seconds). Must be greater than
                    start_seconds.
                  format: float
                  example: 5
                max_fps_limit:
                  type: number
                  minimum: 1
                  description: >-
                    Defines the maximum FPS (frames per second) for the output
                    video. If the input video's FPS is lower than this limit,
                    the output video will retain the input FPS. This is useful
                    for reducing unnecessary frame usage in scenarios where high
                    FPS is not required.
                  example: 12
                assets:
                  type: object
                  properties:
                    audio_file_path:
                      type: string
                      minLength: 1
                      description: >
                        The path of the audio file. This value is either

                        - a direct URL to the file. The URL path must end in a
                        supported file extension.

                        - `file_path` field from the response of the [upload
                        urls
                        API](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).


                        See the [file upload
                        guide](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls#input-file)
                        for details.
                      example: api-assets/id/1234.mp3
                    video_source:
                      type: string
                      enum:
                        - file
                        - youtube
                      description: Choose your video source.
                      example: file
                    video_file_path:
                      type: string
                      description: >
                        Your video file. Required if `video_source` is `file`.
                        This value is either

                        - a direct URL to the file. The URL path must end in a
                        supported file extension.

                        - `file_path` field from the response of the [upload
                        urls
                        API](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).


                        See the [file upload
                        guide](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls#input-file)
                        for details.
                      example: api-assets/id/1234.mp4
                    youtube_url:
                      type: string
                      format: uri
                      description: YouTube URL (required if `video_source` is `youtube`).
                  required:
                    - audio_file_path
                    - video_source
                  description: >-
                    Provide the assets for lip-sync. For video, The
                    `video_source` field determines whether `video_file_path` or
                    `youtube_url` field is used
                  example:
                    audio_file_path: api-assets/id/1234.mp3
                    video_source: file
                    video_file_path: api-assets/id/1234.mp4
                style:
                  type: object
                  properties:
                    generation_mode:
                      default: lite
                      type: string
                      enum:
                        - lite
                        - standard
                        - pro
                      description: >-
                        A specific version of our lip sync system, optimized for
                        different needs.

                        * `lite` -  Fast lip sync - best for simple videos.
                        Costs 1 credit per frame of video.

                        * `standard` -  Natural, accurate lip sync - best for
                        most creators. Requires visible mouth movement in the
                        opening seconds of the input video. Costs 1 credit per
                        frame of video.

                        * `pro` -  Premium fidelity with enhanced detail - best
                        for professionals. Requires visible mouth movement in
                        the opening seconds of the input video. Costs 2 credits
                        per frame of video.


                        If your source is a still image, including a still image
                        saved as a static video, use [AI Talking
                        Photo](https://docs.magichour.ai/api-reference/video-projects/ai-talking-photo)
                        with the original image and your audio instead.


                        Note: `pro` is only available for users on Creator, Pro,
                        and Business tiers.
                                      
                      example: lite
                  description: Attributes used to dictate the style of the output
              required:
                - start_seconds
                - end_seconds
                - assets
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
            res = client.v1.lip_sync.generate(
                assets={
                    "audio_file_path": "/path/to/1234.mp3",
                    "video_file_path": "/path/to/1234.mp4",
                    "video_source": "file",
                },
                end_seconds=5.0,
                start_seconds=0.0,
                max_fps_limit=12.0,
                name="My Lip Sync video",
                wait_for_completion=True,
                download_outputs=True,
                download_directory="."
            )
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.lipSync.generate(
              {
                assets: {
                  audioFilePath: "/path/to/1234.mp3",
                  videoFilePath: "/path/to/1234.mp4",
                  videoSource: "file",
                },
                endSeconds: 5.0,
                maxFpsLimit: 12.0,
                name: "Lip Sync video",
                startSeconds: 0.0,
              },
              {
                waitForCompletion: true,
                downloadOutputs: true,
                downloadDirectory: ".",
              },
            );
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\tnullable \"github.com/magichourhq/magic-hour-go/nullable\"\n\tlip_sync \"github.com/magichourhq/magic-hour-go/resources/v1/lip_sync\"\n\ttypes \"github.com/magichourhq/magic-hour-go/types\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.LipSync.Create(lip_sync.CreateRequest{\n\t\tAssets: types.V1LipSyncCreateBodyAssets{\n\t\t\tAudioFilePath: \"api-assets/id/1234.mp3\",\n\t\t\tVideoFilePath: nullable.NewValue(\"api-assets/id/1234.mp4\"),\n\t\t\tVideoSource:   types.V1LipSyncCreateBodyAssetsVideoSourceEnumFile,\n\t\t},\n\t\tEndSeconds:   5.0,\n\t\tMaxFpsLimit:  nullable.NewValue(12.0),\n\t\tName:         nullable.NewValue(\"My Lip Sync video\"),\n\t\tStartSeconds: 0.0,\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .lip_sync()
                .create(magic_hour::resources::v1::lip_sync::CreateRequest {
                    assets: magic_hour::models::V1LipSyncCreateBodyAssets {
                        audio_file_path: "api-assets/id/1234.mp3".to_string(),
                        video_file_path: Some("api-assets/id/1234.mp4".to_string()),
                        video_source: magic_hour::models::V1LipSyncCreateBodyAssetsVideoSourceEnum::File,
                        ..Default::default()
                    },
                    end_seconds: 5.0,
                    max_fps_limit: Some(12.0),
                    name: Some("My Lip Sync video".to_string()),
                    start_seconds: 0.0,
                    ..Default::default()
                })
                .await;
        - lang: curl
          source: |-
            curl --request POST \
                 --url https://api.magichour.ai/v1/lip-sync \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY" \
                 --header 'content-type: application/json' \
                 --data '
            {
              "name": "My Lip Sync video",
              "start_seconds": 0,
              "end_seconds": 5,
              "max_fps_limit": 12,
              "assets": {
                "audio_file_path": "api-assets/id/1234.mp3",
                "video_source": "file",
                "video_file_path": "api-assets/id/1234.mp4"
              },
              "style": {
                "generation_mode": "lite"
              }
            }
            '
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/lip-sync",
              CURLOPT_RETURNTRANSFER => true,
              CURLOPT_ENCODING => "",
              CURLOPT_MAXREDIRS => 10,
              CURLOPT_TIMEOUT => 30,
              CURLOPT_HTTP_VERSION => CURL_HTTP_VERSION_1_1,
              CURLOPT_CUSTOMREQUEST => "POST",
              CURLOPT_POSTFIELDS => json_encode([
                'name' => 'My Lip Sync video',
                'start_seconds' => 0,
                'end_seconds' => 5,
                'max_fps_limit' => 12,
                'assets' => [
                    'audio_file_path' => 'api-assets/id/1234.mp3',
                    'video_source' => 'file',
                    'video_file_path' => 'api-assets/id/1234.mp4'
                ],
                'style' => [
                    'generation_mode' => 'lite'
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
            Unirest.post("https://api.magichour.ai/v1/lip-sync")
              .header("accept", "application/json")
              .header("content-type", "application/json")
              .header("authorization", "Bearer <token>")
              .body("{\"name\":\"My Lip Sync video\",\"start_seconds\":0,\"end_seconds\":5,\"max_fps_limit\":12,\"assets\":{\"audio_file_path\":\"api-assets/id/1234.mp3\",\"video_source\":\"file\",\"video_file_path\":\"api-assets/id/1234.mp4\"},\"style\":{\"generation_mode\":\"lite\"}}")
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