> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Character Replace

> Recast a subject in existing footage or transfer its motion onto a reference character. Supply assets.video_file_path, assets.image_file_path and the selected start_seconds/end_seconds interval. style.mode replace substitutes the subject in the source scene; animate transfers the performance onto the reference image's character and composition. For face-only identity changes that retain the source body and clothing, use Face Swap Video instead. Costs credits and returns a project ID; poll GET /v1/video-projects/{id} for status and downloads. Read the parameter definitions for model-dependent duration, resolution, prompt direction and subject-selection controls. Review the intended subject, character likeness, action timing and scene continuity.



## OpenAPI

````yaml /api-reference/openapi.json post /v1/character-replace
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
  /v1/character-replace:
    post:
      tags:
        - Video Projects
      summary: Character Replace
      description: >-
        Recast a subject in existing footage or transfer its motion onto a
        reference character. Supply assets.video_file_path,
        assets.image_file_path and the selected start_seconds/end_seconds
        interval. style.mode replace substitutes the subject in the source
        scene; animate transfers the performance onto the reference image's
        character and composition. For face-only identity changes that retain
        the source body and clothing, use Face Swap Video instead. Costs credits
        and returns a project ID; poll GET /v1/video-projects/{id} for status
        and downloads. Read the parameter definitions for model-dependent
        duration, resolution, prompt direction and subject-selection controls.
        Review the intended subject, character likeness, action timing and scene
        continuity.
      operationId: characterReplace.createVideo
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
                  example: My Character Replace video
                  default: Character Replace - dateTime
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
                    End time of your clip (seconds). Must be greater than
                    start_seconds.
                  format: float
                  example: 5
                model:
                  default: wan-animate
                  type: string
                  enum:
                    - wan-animate
                    - kling-3.0
                    - kling-4.0
                    - minimax-h3
                  description: >-
                    Model to use. Defaults to `wan-animate`.


                    * **`wan-animate`**: 480p, 720p. Supports `points` subject
                    selection.

                    * **`kling-3.0`**: 720p, 1080p. Clips of 3–30 seconds in
                    `animate` mode or 3–10 seconds in `replace` mode. Picks the
                    main person automatically, so `points` are rejected.

                    * **`kling-4.0`**: 720p, 1080p. Clips of 3–30 seconds in
                    `replace` mode. Picks the main person automatically, so
                    `points` are rejected.

                    * **`minimax-h3`**: 480p, 720p, 1080p. Clips of 1–60 seconds
                    in `animate` mode or 1–30 seconds in `replace` mode. Subject
                    `points` are `replace`-only; `animate` with `selection_mode`
                    `point` returns 422, and with `auto` or no `selection_mode`
                    the points are ignored.
                  example: wan-animate
                resolution:
                  type: string
                  enum:
                    - 480p
                    - 720p
                    - 1080p
                  description: >-
                    Output video resolution. Must be supported by `model`.
                    Defaults to the lowest resolution available on your plan for
                    that model.
                  example: 480p
                assets:
                  type: object
                  properties:
                    video_file_path:
                      type: string
                      minLength: 1
                      description: >
                        Source video containing the subject to replace or
                        animate. This value is either

                        - a direct URL to the file. The URL path must end in a
                        supported file extension.

                        - `file_path` field from the response of the [upload
                        urls
                        API](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).


                        See the [file upload
                        guide](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls#input-file)
                        for details.
                      example: api-assets/id/1234.mp4
                    image_file_path:
                      type: string
                      minLength: 1
                      description: >
                        Reference character image used as the replacement or
                        animation target. This value is either

                        - a direct URL to the file. The URL path must end in a
                        supported file extension.

                        - `file_path` field from the response of the [upload
                        urls
                        API](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls).


                        See the [file upload
                        guide](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls#input-file)
                        for details.
                      example: api-assets/id/5678.png
                  required:
                    - video_file_path
                    - image_file_path
                  description: Source video and reference character image for the job.
                style:
                  type: object
                  properties:
                    mode:
                      type: string
                      enum:
                        - replace
                        - animate
                      description: >-
                        Processing mode. `replace` swaps the detected subject
                        with your reference character. `animate` transfers
                        motion from the video onto your character image.
                      example: replace
                    prompt:
                      type: string
                      maxLength: 2000
                      description: >-
                        Optional direction. Supported by kling-3.0, kling-4.0,
                        minimax-h3. For MiniMax H3 in replace mode, ignored and
                        not saved when `selection_mode` is `point`; applies only
                        to automatic person selection.
                    selection_mode:
                      type: string
                      enum:
                        - auto
                        - point
                      description: >-
                        How to locate the subject in the source video. `auto`
                        detects a person automatically. `point` uses your
                        `points` to mark the subject and is supported by
                        `wan-animate`, `minimax-h3`. `minimax-h3` subject
                        `points` are `replace`-only; `animate` with
                        `selection_mode` `point` returns 422, and with `auto` or
                        no `selection_mode` the points are ignored. Defaults to
                        `auto`.
                      example: auto
                    points:
                      type: array
                      items:
                        type: object
                        properties:
                          position_x:
                            type: integer
                            minimum: 0
                            description: >-
                              Horizontal pixel coordinate in the source video
                              frame at `time_seconds`, measured from the left
                              edge.
                            example: 320
                          position_y:
                            type: integer
                            minimum: 0
                            description: >-
                              Vertical pixel coordinate in the source video
                              frame at `time_seconds`, measured from the top
                              edge.
                            example: 180
                          time_seconds:
                            type: number
                            minimum: 0
                            description: >-
                              Timestamp on the source video timeline in seconds.
                              Uses the same clock as `start_seconds` and
                              `end_seconds`. For MiniMax H3 manual replacement,
                              `start_seconds <= time_seconds < end_seconds`.
                            format: float
                            example: 2.5
                        required:
                          - position_x
                          - position_y
                          - time_seconds
                      description: >-
                        On-frame markers for manual subject selection. Required
                        when `selection_mode` is `point`. Ignored when
                        `selection_mode` is `auto` or omitted. Rejected for
                        models without subject selection (supported by
                        `wan-animate`, `minimax-h3`). `minimax-h3` subject
                        `points` are `replace`-only; `animate` with
                        `selection_mode` `point` returns 422, and with `auto` or
                        no `selection_mode` the points are ignored. MiniMax H3
                        manual replacement accepts 1 to 10 points; each must
                        satisfy `start_seconds <= time_seconds < end_seconds`.
                  description: >-
                    Optional style controls for replace vs animate mode and
                    subject selection.
                  example:
                    mode: replace
                    selection_mode: auto
              required:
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
            res = client.v1.character_replace.generate(
                assets={
                    "image_file_path": "/path/to/5678.png",
                    "video_file_path": "/path/to/1234.mp4",
                },
                end_seconds=5.0,
                model="wan-animate",
                name="My Character Replace video",
                resolution="480p",
                start_seconds=0.0,
                style={"mode": "replace", "selection_mode": "auto"},
                wait_for_completion=True,
                download_outputs=True,
                download_directory="."
            )
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.characterReplace.generate(
              {
                assets: {
                  imageFilePath: "/path/to/5678.png",
                  videoFilePath: "/path/to/1234.mp4",
                },
                endSeconds: 5.0,
                name: "My Character Replace video",
                resolution: "480p",
                startSeconds: 0.0,
                style: { mode: "replace", selectionMode: "auto" },
              },
              {
                waitForCompletion: true,
                downloadOutputs: true,
                downloadDirectory: ".",
              },
            );
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\tnullable \"github.com/magichourhq/magic-hour-go/nullable\"\n\tcharacter_replace \"github.com/magichourhq/magic-hour-go/resources/v1/character_replace\"\n\ttypes \"github.com/magichourhq/magic-hour-go/types\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.CharacterReplace.Create(character_replace.CreateRequest{\n\t\tAssets: types.V1CharacterReplaceCreateBodyAssets{\n\t\t\tImageFilePath: \"api-assets/id/5678.png\",\n\t\t\tVideoFilePath: \"api-assets/id/1234.mp4\",\n\t\t},\n\t\tEndSeconds:   5.0,\n\t\tModel:        nullable.NewValue(types.V1CharacterReplaceCreateBodyModelEnumWanAnimate),\n\t\tName:         nullable.NewValue(\"My Character Replace video\"),\n\t\tResolution:   nullable.NewValue(types.V1CharacterReplaceCreateBodyResolutionEnum480p),\n\t\tStartSeconds: nullable.NewValue(0.0),\n\t\tStyle: nullable.NewValue(types.V1CharacterReplaceCreateBodyStyle{\n\t\t\tMode:          nullable.NewValue(types.V1CharacterReplaceCreateBodyStyleModeEnumReplace),\n\t\t\tSelectionMode: nullable.NewValue(types.V1CharacterReplaceCreateBodyStyleSelectionModeEnumAuto),\n\t\t}),\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .character_replace()
                .create(magic_hour::resources::v1::character_replace::CreateRequest {
                    assets: magic_hour::models::V1CharacterReplaceCreateBodyAssets {
                        image_file_path: "api-assets/id/5678.png".to_string(),
                        video_file_path: "api-assets/id/1234.mp4".to_string(),
                    },
                    end_seconds: 5.0,
                    model: Some(
                        magic_hour::models::V1CharacterReplaceCreateBodyModelEnum::WanAnimate,
                    ),
                    name: Some("My Character Replace video".to_string()),
                    resolution: Some(
                        magic_hour::models::V1CharacterReplaceCreateBodyResolutionEnum::Enum480p,
                    ),
                    start_seconds: Some(0.0),
                    style: Some(magic_hour::models::V1CharacterReplaceCreateBodyStyle {
                        mode: Some(
                            magic_hour::models::V1CharacterReplaceCreateBodyStyleModeEnum::Replace,
                        ),
                        selection_mode: Some(
                            magic_hour::models::V1CharacterReplaceCreateBodyStyleSelectionModeEnum::Auto,
                        ),
                        ..Default::default()
                    }),
                })
                .await;
        - lang: curl
          source: |-
            curl --request POST \
                 --url https://api.magichour.ai/v1/character-replace \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY" \
                 --header 'content-type: application/json' \
                 --data '
            {
              "name": "My Character Replace video",
              "start_seconds": 0,
              "end_seconds": 5,
              "model": "wan-animate",
              "resolution": "480p",
              "assets": {
                "video_file_path": "api-assets/id/1234.mp4",
                "image_file_path": "api-assets/id/5678.png"
              },
              "style": {
                "mode": "replace",
                "selection_mode": "auto"
              }
            }
            '
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/character-replace",
              CURLOPT_RETURNTRANSFER => true,
              CURLOPT_ENCODING => "",
              CURLOPT_MAXREDIRS => 10,
              CURLOPT_TIMEOUT => 30,
              CURLOPT_HTTP_VERSION => CURL_HTTP_VERSION_1_1,
              CURLOPT_CUSTOMREQUEST => "POST",
              CURLOPT_POSTFIELDS => json_encode([
                'name' => 'My Character Replace video',
                'start_seconds' => 0,
                'end_seconds' => 5,
                'model' => 'wan-animate',
                'resolution' => '480p',
                'assets' => [
                    'video_file_path' => 'api-assets/id/1234.mp4',
                    'image_file_path' => 'api-assets/id/5678.png'
                ],
                'style' => [
                    'mode' => 'replace',
                    'selection_mode' => 'auto'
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
            Unirest.post("https://api.magichour.ai/v1/character-replace")
              .header("accept", "application/json")
              .header("content-type", "application/json")
              .header("authorization", "Bearer <token>")
              .body("{\"name\":\"My Character Replace video\",\"start_seconds\":0,\"end_seconds\":5,\"model\":\"wan-animate\",\"resolution\":\"480p\",\"assets\":{\"video_file_path\":\"api-assets/id/1234.mp4\",\"image_file_path\":\"api-assets/id/5678.png\"},\"style\":{\"mode\":\"replace\",\"selection_mode\":\"auto\"}}")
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