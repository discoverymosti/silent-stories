> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Get video details

> Check the progress of a video project. The `downloads` field is populated after a successful render.
  
**Statuses**
- `queued` — waiting to start
- `rendering` — in progress
- `complete` — ready; see `downloads`
- `error` — a failure occurred (see `error`)
- `canceled` — user canceled
- `draft` — not used



## OpenAPI

````yaml /api-reference/openapi.json get /v1/video-projects/{id}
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
  /v1/video-projects/{id}:
    get:
      tags:
        - Video Projects
      summary: Get video details
      description: >-
        Check the progress of a video project. The `downloads` field is
        populated after a successful render.
          
        **Statuses**

        - `queued` — waiting to start

        - `rendering` — in progress

        - `complete` — ready; see `downloads`

        - `error` — a failure occurred (see `error`)

        - `canceled` — user canceled

        - `draft` — not used
      operationId: videoProjects.getDetails
      parameters:
        - name: id
          in: path
          required: true
          schema:
            type: string
            example: cuid-example
          description: >-
            Unique ID of the video project. This value is returned by all of the
            POST APIs that create a video.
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
                  name:
                    type: string
                    nullable: true
                    description: The name of the video.
                    example: Example Name
                  status:
                    type: string
                    enum:
                      - draft
                      - queued
                      - rendering
                      - complete
                      - error
                      - canceled
                    description: >-
                      The status of the video.


                      - `draft` - the project was created but has not been
                      submitted for rendering

                      - `queued` - the job is waiting for an available server

                      - `rendering` - the job is being processed; the
                      `video.started` webhook event fires when rendering begins

                      - `complete` - the job finished successfully; fires
                      `video.completed`

                      - `error` - the job failed during processing; fires
                      `video.errored`

                      - `canceled` - the job was manually canceled (for example
                      from the Magic Hour web app)


                      **Note:** `rendering`, `complete`, and `error` have
                      matching webhook events; `canceled` does not - a canceled
                      job emits no webhook event, so poll this endpoint to
                      detect cancellation.
                    example: complete
                  type:
                    type: string
                    description: >-
                      The type of the video project. Possible values are
                      ANIMATION, AUTO_SUBTITLE, VIDEO_TO_VIDEO, FACE_SWAP,
                      TEXT_TO_VIDEO, IMAGE_TO_VIDEO, LIP_SYNC, TALKING_PHOTO,
                      AVATAR, VIDEO_UPSCALER, VIDEO_EDITOR, CHARACTER_REPLACE,
                      VIDEO_COLORIZER, VIDEO_WATERMARK_REMOVER,
                      VIDEO_COLOR_GRADER, VIDEO_TRANSLATOR, MUSIC_VIDEO,
                      VIDEO_REMIXER, MOTION_GRAPHICS, TRANSITIONS, EXTEND,
                      AUDIO_TO_VIDEO, VIDEO_EXPANDER, UGC_AD
                    example: FACE_SWAP
                  created_at:
                    type: string
                    format: date-time
                  width:
                    type: integer
                    description: >-
                      The width of the final output video. A value of -1
                      indicates the width can be ignored.
                    example: 1200
                  height:
                    type: integer
                    description: >-
                      The height of the final output video. A value of -1
                      indicates the height can be ignored.
                    example: 674
                  enabled:
                    type: boolean
                    description: Whether this resource is active. If false, it is deleted.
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
                  fps:
                    type: number
                    description: >-
                      Frame rate of the video. If the status is not 'complete',
                      the frame rate is an estimate and will be adjusted when
                      the video completes.
                    example: 30
                  error:
                    type: object
                    properties:
                      message:
                        type: string
                        description: Details on the reason why a failure happened.
                        example: Please use an image with a detectable face
                      code:
                        type: string
                        example: no_source_face
                        description: An error code to indicate why a failure happened.
                    required:
                      - message
                      - code
                    nullable: true
                    description: >-
                      In the case of an error, this object will contain the
                      error encountered during video render
                    example: null
                  downloads:
                    type: array
                    items:
                      type: object
                      properties:
                        url:
                          type: string
                          format: uri
                          example: >-
                            https://d28dkohlqf5vwj.cloudfront.net/api-assets/examples/face-swap-compressed.mp4
                        expires_at:
                          type: string
                          format: date-time
                          example: '2099-01-01T00:00:00.000Z'
                      required:
                        - url
                        - expires_at
                      description: >-
                        The download url and expiration date of the image
                        project
                required:
                  - id
                  - name
                  - status
                  - type
                  - created_at
                  - width
                  - height
                  - enabled
                  - start_seconds
                  - end_seconds
                  - credits_charged
                  - fps
                  - error
                  - downloads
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
            res = client.v1.video_projects.get(id="cuid-example")
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.videoProjects.get({ id: "cuid-example"
            });
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\tvideo_projects \"github.com/magichourhq/magic-hour-go/resources/v1/video_projects\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.VideoProjects.Get(video_projects.GetRequest{\n\t\tId: \"cuid-example\",\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .video_projects()
                .get(magic_hour::resources::v1::video_projects::GetRequest {
                    id: "cuid-example".to_string(),
                })
                .await;
        - lang: curl
          source: |-
            curl --request GET \
                 --url https://api.magichour.ai/v1/video-projects/id \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY"
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/video-projects/id",
              CURLOPT_RETURNTRANSFER => true,
              CURLOPT_ENCODING => "",
              CURLOPT_MAXREDIRS => 10,
              CURLOPT_TIMEOUT => 30,
              CURLOPT_HTTP_VERSION => CURL_HTTP_VERSION_1_1,
              CURLOPT_CUSTOMREQUEST => "GET",
              CURLOPT_HTTPHEADER => [
                "accept: application/json",
                "authorization: Bearer <token>"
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
            Unirest.get("https://api.magichour.ai/v1/video-projects/id")
              .header("accept", "application/json")
              .header("authorization", "Bearer <token>")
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