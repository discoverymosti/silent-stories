> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Estimate image credits

> Get the credits an image create request charges. Pass `tool`, then the fields below that the tool's create request uses, with the same values. Does not create a project or spend credits. It prices the fields passed here. It does not check your plan, your balance or the rest of the create request.



## OpenAPI

````yaml /api-reference/openapi.json get /v1/estimate/image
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
  /v1/estimate/image:
    get:
      tags:
        - Image Projects
      summary: Estimate image credits
      description: >-
        Get the credits an image create request charges. Pass `tool`, then the
        fields below that the tool's create request uses, with the same values.
        Does not create a project or spend credits. It prices the fields passed
        here. It does not check your plan, your balance or the rest of the
        create request.
      operationId: estimate.image
      parameters:
        - name: tool
          in: query
          description: >-
            The create endpoint to price, named by its path. For example
            `ai-image-editor` for `POST /v1/ai-image-editor`.
          required: true
          schema:
            type: string
            enum:
              - ai-image-generator
              - ai-image-editor
              - ai-image-upscaler
              - body-swap
              - head-swap
              - face-swap-photo
              - ai-clothes-changer
              - ai-face-editor
              - ai-gif-generator
              - ai-headshot-generator
              - ai-meme-generator
              - ai-qr-code-generator
              - image-background-remover
              - photo-colorizer
            example: ai-image-editor
        - name: model
          in: query
          description: >-
            The `model` of the create request. Used by `ai-image-generator`,
            `ai-image-editor`.
          schema:
            type: string
            example: nano-banana-2.1
        - name: resolution
          in: query
          description: >-
            The `resolution` of the create request. Used by
            `ai-image-generator`, `ai-image-editor`, `body-swap`. One of
            `640px`, `1k`, `2k`, `4k`.
          schema:
            type: string
            example: 2k
        - name: image_count
          in: query
          description: >-
            The `image_count` of the create request. Used by
            `ai-image-generator`, `ai-image-editor`. Defaults to 1.
          schema:
            type: integer
            example: 4
        - name: scale_factor
          in: query
          description: >-
            The `scale_factor` of the create request. Used by
            `ai-image-upscaler`. One of `2`, `4`.
          schema:
            type: number
        - name: mode
          in: query
          description: >-
            The `style.mode` of the create request. Used by `ai-image-upscaler`.
            One of `preserve`, `balanced`, `creative`. Defaults to `balanced`.
          schema:
            type: string
      responses:
        '200':
          description: Success
          content:
            application/json:
              schema:
                type: object
                properties:
                  estimated_credits:
                    type: integer
                    description: Credits a create request with these fields charges.
                    example: 150
                required:
                  - estimated_credits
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
            res = client.v1.estimate.image.list(
                tool="ai-image-editor", image_count=4, model="nano-banana-2.1", resolution="2k"
            )
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.estimate.image.list({ tool:
            "ai-image-editor" });
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\timage \"github.com/magichourhq/magic-hour-go/resources/v1/estimate/image\"\n\ttypes \"github.com/magichourhq/magic-hour-go/types\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.Estimate.Image.List(image.ListRequest{\n\t\tTool: types.V1EstimateImageListToolEnumAiImageEditor,\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .estimate()
                .image()
                .list(magic_hour::resources::v1::estimate::image::ListRequest {
                    tool: magic_hour::models::V1EstimateImageListToolEnum::AiImageEditor,
                    ..Default::default()
                })
                .await;
        - lang: curl
          source: |-
            curl --request GET \
                 --url https://api.magichour.ai/v1/estimate/image \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY"
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/estimate/image",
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
            Unirest.get("https://api.magichour.ai/v1/estimate/image")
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