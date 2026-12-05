> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Auto Subtitle Generator

> Generate an MP4 with burned-in captions in the video’s spoken language. Use the returned project ID with [Get video details](https://docs.magichour.ai/api-reference/video-projects/get-video-details). When the status is `complete`, download the video from `downloads[].url`. The API offers no SRT or VTT export.



## OpenAPI

````yaml /api-reference/openapi.json post /v1/auto-subtitle-generator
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
  /v1/auto-subtitle-generator:
    post:
      tags:
        - Video Projects
      summary: Auto Subtitle Generator
      description: >-
        Generate an MP4 with burned-in captions in the video’s spoken language.
        Use the returned project ID with [Get video
        details](https://docs.magichour.ai/api-reference/video-projects/get-video-details).
        When the status is `complete`, download the video from
        `downloads[].url`. The API offers no SRT or VTT export.
      operationId: autoSubtitleGenerator.createVideo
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
                  example: My Auto Subtitle video
                  default: Auto Subtitle - dateTime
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
                assets:
                  type: object
                  properties:
                    video_file_path:
                      type: string
                      minLength: 1
                      description: >
                        This is the video used to add subtitles. This value is
                        either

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
                  description: Provide the assets for auto subtitle generator
                style:
                  type: object
                  properties:
                    template:
                      type: string
                      enum:
                        - karaoke
                        - cinematic
                        - minimalist
                        - highlight
                      description: >-
                        Preset subtitle templates. Please visit
                        https://magichour.ai/create/auto-subtitle-generator to
                        see the style of the existing templates.
                      example: karaoke
                    custom_config:
                      type: object
                      properties:
                        font:
                          type: string
                          description: >-
                            Font name from Google Fonts. Not all fonts support
                            all languages or character sets. 

                            We recommend verifying language support and
                            appearance directly on https://fonts.google.com
                            before use.
                          example: Noto Sans
                        font_size:
                          type: number
                          description: >-
                            Font size in pixels. If not provided, the font size
                            is automatically calculated based on the video
                            resolution.
                          example: 24
                        font_style:
                          type: string
                          description: >-
                            Use a style the selected Google Font offers. If it
                            only offers Regular, set font_style to regular.
                          example: normal
                        text_color:
                          type: string
                          description: Primary text color in hex format
                          example: '#FFFFFF'
                        highlighted_text_color:
                          type: string
                          description: Color used to highlight the current spoken text
                          example: '#FFD700'
                        stroke_color:
                          type: string
                          description: Stroke (outline) color of the text
                          example: '#000000'
                        stroke_width:
                          type: number
                          description: >-
                            Width of the text stroke in pixels. If
                            `stroke_color` is provided, but `stroke_width` is
                            not, the `stroke_width` will be calculated
                            automatically based on the font size.
                          example: 1
                        vertical_position:
                          type: string
                          description: >-
                            Vertical alignment of the text (e.g., top, center,
                            bottom)
                          example: bottom
                        horizontal_position:
                          type: string
                          description: >-
                            Horizontal alignment of the text (e.g., left,
                            center, right)
                          example: center
                      description: Custom subtitle configuration.
                  description: >
                    Style of the subtitle. At least one of `.style.template` or
                    `.style.custom_config` must be provided. 

                    * If only `.style.template` is provided, default values for
                    the template will be used.

                    * If both are provided, the fields in `.style.custom_config`
                    will be used to overwrite the fields in `.style.template`.

                    * If only `.style.custom_config` is provided, then all
                    fields in `.style.custom_config` will be used.


                    To use custom config only, the following `custom_config`
                    params are required:

                    * `.style.custom_config.font`

                    * `.style.custom_config.text_color`

                    * `.style.custom_config.vertical_position`

                    * `.style.custom_config.horizontal_position`
              required:
                - start_seconds
                - end_seconds
                - assets
                - style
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
            res = client.v1.auto_subtitle_generator.generate(
                assets={"video_file_path": "/path/to/1234.mp4"},
                end_seconds=5.0,
                start_seconds=0.0,
                style={"template": "karaoke"},
                name="My Auto Subtitle video",
                wait_for_completion=True,
                download_outputs=True,
                download_directory="."
            )
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.autoSubtitleGenerator.generate(
              {
                assets: { videoFilePath: "/path/to/1234.mp4" },
                endSeconds: 5.0,
                name: "Auto Subtitle video",
                startSeconds: 0.0,
                style: { template: "karaoke" },
              },
              {
                waitForCompletion: true,
                downloadOutputs: true,
                downloadDirectory: ".",
              },
            );
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\tnullable \"github.com/magichourhq/magic-hour-go/nullable\"\n\tauto_subtitle_generator \"github.com/magichourhq/magic-hour-go/resources/v1/auto_subtitle_generator\"\n\ttypes \"github.com/magichourhq/magic-hour-go/types\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.AutoSubtitleGenerator.Create(auto_subtitle_generator.CreateRequest{\n\t\tAssets: types.V1AutoSubtitleGeneratorCreateBodyAssets{\n\t\t\tVideoFilePath: \"api-assets/id/1234.mp4\",\n\t\t},\n\t\tEndSeconds:   5.0,\n\t\tName:         nullable.NewValue(\"My Auto Subtitle video\"),\n\t\tStartSeconds: 0.0,\n\t\tStyle: types.V1AutoSubtitleGeneratorCreateBodyStyle{\n\t\t\tTemplate: nullable.NewValue(types.V1AutoSubtitleGeneratorCreateBodyStyleTemplateEnumKaraoke),\n\t\t},\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .auto_subtitle_generator()
                .create(magic_hour::resources::v1::auto_subtitle_generator::CreateRequest {
                    assets: magic_hour::models::V1AutoSubtitleGeneratorCreateBodyAssets {
                        video_file_path: "api-assets/id/1234.mp4".to_string(),
                    },
                    end_seconds: 5.0,
                    name: Some("My Auto Subtitle video".to_string()),
                    start_seconds: 0.0,
                    style: magic_hour::models::V1AutoSubtitleGeneratorCreateBodyStyle {
                        template: Some(
                            magic_hour::models::V1AutoSubtitleGeneratorCreateBodyStyleTemplateEnum::Karaoke,
                        ),
                        ..Default::default()
                    },
                })
                .await;
        - lang: curl
          source: |-
            curl --request POST \
                 --url https://api.magichour.ai/v1/auto-subtitle-generator \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY" \
                 --header 'content-type: application/json' \
                 --data '
            {
              "name": "My Auto Subtitle video",
              "start_seconds": 0,
              "end_seconds": 5,
              "assets": {
                "video_file_path": "api-assets/id/1234.mp4"
              },
              "style": {
                "template": "karaoke",
                "custom_config": {
                  "font": "Noto Sans",
                  "font_size": 24,
                  "font_style": "normal",
                  "text_color": "#FFFFFF",
                  "highlighted_text_color": "#FFD700",
                  "stroke_color": "#000000",
                  "stroke_width": 1,
                  "vertical_position": "bottom",
                  "horizontal_position": "center"
                }
              }
            }
            '
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/auto-subtitle-generator",
              CURLOPT_RETURNTRANSFER => true,
              CURLOPT_ENCODING => "",
              CURLOPT_MAXREDIRS => 10,
              CURLOPT_TIMEOUT => 30,
              CURLOPT_HTTP_VERSION => CURL_HTTP_VERSION_1_1,
              CURLOPT_CUSTOMREQUEST => "POST",
              CURLOPT_POSTFIELDS => json_encode([
                'name' => 'My Auto Subtitle video',
                'start_seconds' => 0,
                'end_seconds' => 5,
                'assets' => [
                    'video_file_path' => 'api-assets/id/1234.mp4'
                ],
                'style' => [
                    'template' => 'karaoke',
                    'custom_config' => [
                            'font' => 'Noto Sans',
                            'font_size' => 24,
                            'font_style' => 'normal',
                            'text_color' => '#FFFFFF',
                            'highlighted_text_color' => '#FFD700',
                            'stroke_color' => '#000000',
                            'stroke_width' => 1,
                            'vertical_position' => 'bottom',
                            'horizontal_position' => 'center'
                    ]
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
            Unirest.post("https://api.magichour.ai/v1/auto-subtitle-generator")
              .header("accept", "application/json")
              .header("content-type", "application/json")
              .header("authorization", "Bearer <token>")
              .body("{\"name\":\"My Auto Subtitle video\",\"start_seconds\":0,\"end_seconds\":5,\"assets\":{\"video_file_path\":\"api-assets/id/1234.mp4\"},\"style\":{\"template\":\"karaoke\",\"custom_config\":{\"font\":\"Noto Sans\",\"font_size\":24,\"font_style\":\"normal\",\"text_color\":\"#FFFFFF\",\"highlighted_text_color\":\"#FFD700\",\"stroke_color\":\"#000000\",\"stroke_width\":1,\"vertical_position\":\"bottom\",\"horizontal_position\":\"center\"}}}")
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