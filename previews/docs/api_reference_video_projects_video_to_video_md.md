> ## Documentation Index
> Fetch the complete documentation index at: https://docs.magichour.ai/llms.txt
> Use this file to discover all available pages before exploring further.

# Video-to-Video

> **What this API does**

Create the same Video To Video you can make in the browser, but programmatically, so you can automate it, run it at scale, or connect it to your own app or workflow.
    
**Good for**
- Automation and batch processing  
- Adding video to video into apps, pipelines, or tools  

**How it works (3 steps)**
1) Upload your inputs (video, image, or audio) with [Generate Upload URLs](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls) and copy the `file_path`.  
2) Send a request to create a video to video job with the basic fields.  
3) Check the job status until it's `complete`, then download the result from `downloads`.

**Key options**
- Inputs: usually a file, sometimes a YouTube link, depending on project type  
- Resolution: output size and plan requirements vary by workflow and model. Some workflows derive output size from the input video.
- Extra fields: e.g. `face_swap_mode`, `start_seconds`/`end_seconds`, or a text prompt  

**Cost**  
Credits are charged when the job is queued (`credits_charged` in the response). Tools billed per frame charge an estimate and settle to the frames that actually render once the job finishes; tools billed per second charge the final amount upfront. Failed jobs are refunded.

For detailed examples, see the [product page](https://magichour.ai/products/video-to-video).

V3 request example (upload both assets first):
```json
{"start_seconds":0,"end_seconds":2,"width":1024,"height":704,"fps":30,"fps_resolution":"HALF","style":{"art_style":"Studio Ghibli","version":"v3","model":"default"},"assets":{"video_source":"file","video_file_path":"api-assets/id/video.mp4","initial_image_path":"api-assets/id/reference.png"}}
```
V3 supports up to 1,200 output frames for square videos and 800 otherwise.



## OpenAPI

````yaml /api-reference/openapi.json post /v1/video-to-video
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
  /v1/video-to-video:
    post:
      tags:
        - Video Projects
      summary: Video-to-Video
      description: >-
        **What this API does**


        Create the same Video To Video you can make in the browser, but
        programmatically, so you can automate it, run it at scale, or connect it
        to your own app or workflow.
            
        **Good for**

        - Automation and batch processing  

        - Adding video to video into apps, pipelines, or tools  


        **How it works (3 steps)**

        1) Upload your inputs (video, image, or audio) with [Generate Upload
        URLs](https://docs.magichour.ai/api-reference/files/generate-asset-upload-urls)
        and copy the `file_path`.  

        2) Send a request to create a video to video job with the basic
        fields.  

        3) Check the job status until it's `complete`, then download the result
        from `downloads`.


        **Key options**

        - Inputs: usually a file, sometimes a YouTube link, depending on project
        type  

        - Resolution: output size and plan requirements vary by workflow and
        model. Some workflows derive output size from the input video.

        - Extra fields: e.g. `face_swap_mode`, `start_seconds`/`end_seconds`, or
        a text prompt  


        **Cost**  

        Credits are charged when the job is queued (`credits_charged` in the
        response). Tools billed per frame charge an estimate and settle to the
        frames that actually render once the job finishes; tools billed per
        second charge the final amount upfront. Failed jobs are refunded.


        For detailed examples, see the [product
        page](https://magichour.ai/products/video-to-video).


        V3 request example (upload both assets first):

        ```json

        {"start_seconds":0,"end_seconds":2,"width":1024,"height":704,"fps":30,"fps_resolution":"HALF","style":{"art_style":"Studio
        Ghibli","version":"v3","model":"default"},"assets":{"video_source":"file","video_file_path":"api-assets/id/video.mp4","initial_image_path":"api-assets/id/reference.png"}}

        ```

        V3 supports up to 1,200 output frames for square videos and 800
        otherwise.
      operationId: videoToVideo.createVideo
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
                  example: My Video To Video video
                  default: Video To Video - dateTime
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
                height:
                  nullable: true
                  description: >-
                    Source video height in integer pixels. Required and positive
                    for v3; ignored for v1/v2.
                  deprecated: false
                  type: integer
                  example: 704
                fps:
                  default: 30
                  type: number
                  minimum: 1
                  description: >-
                    Source video FPS for v3 frame limits and estimated credits.
                    Defaults to 30; final charges settle to rendered frames.
                  example: 30
                width:
                  nullable: true
                  description: >-
                    Source video width in integer pixels. Required and positive
                    for v3; ignored for v1/v2.
                  deprecated: false
                  type: integer
                  example: 1024
                fps_resolution:
                  default: HALF
                  type: string
                  enum:
                    - FULL
                    - HALF
                  description: >-
                    Determines whether the resulting video will have the same
                    frame per second as the original video, or half.

                    * `FULL` - the result video will have the same FPS as the
                    input video

                    * `HALF` - the result video will have half the FPS as the
                    input video
                  example: HALF
                style:
                  type: object
                  properties:
                    art_style:
                      type: string
                      enum:
                        - WWI Soldier
                        - Minecraft
                        - Watercolor
                        - Chalkboard
                        - Pixel
                        - Rick & Morty
                        - Sketch
                        - Roblox
                        - Hitman
                        - Joker
                        - Darth Maul
                        - Jon Snow
                        - Dexter's Lab
                        - Darth Vader
                        - Shadow
                        - Bronze Statue
                        - Toy Story
                        - Puppets
                        - Yarn
                        - Obsidian Gods
                        - Claymation
                        - James Bond
                        - Retro Sci-Fi
                        - Chrome
                        - Lego
                        - Origami
                        - Scorpion
                        - Ash Ketchum
                        - Terra Cotta Soldiers
                        - Obi-Wan
                        - Venom
                        - Scream
                        - Matrix
                        - Crusader
                        - Batman
                        - Superman
                        - Deadpool
                        - Ghost
                        - Iron Man
                        - Warzone
                        - Thanos
                        - Tarzan
                        - Polish Hussar
                        - Gladiators
                        - Grim Reaper
                        - Hulk
                        - Candle
                        - Anime Ninja
                        - Sand Sculpture
                        - Spiderman
                        - Ash Skeleton
                        - Sub-Zero
                        - Hades
                        - Studio Ghibli
                        - Comic
                        - Gojo
                        - Diorama
                        - Mad Max
                        - Dragon Rider Knight
                        - Nightmare
                        - Pennywise
                        - One Punch Man
                        - Anime Aviator
                        - Slime
                        - Sandpaper
                        - Spray Paint
                        - Flash
                        - Impressionism
                        - Master Chief
                        - Solid Snake
                        - Street Fighter
                        - Hologram
                        - Plague Doctor
                        - South Park
                        - GTA
                        - Chess
                        - Chalk Dust
                        - Clay
                        - Peely
                        - Pepe the Frog
                        - Tarot Card
                        - Ninja Turtle
                        - Tribal Warrior
                        - Bubble Wrap
                        - Glass Sculpture
                        - Frankenstein
                        - Napoleon Painting
                        - Pokémon Trainer
                        - Invader Zim
                        - Terminator
                        - Cuphead Devil
                        - Cyclops
                        - Luigi
                        - Mythra
                        - Phoenix Wright
                        - Swamp Creatures
                        - Vikings
                        - Fossils
                        - Cyber Samurai
                        - Ice and Fire
                        - Braveheart
                        - Fire Golems
                        - Golden Scarabs
                        - Black Ink
                        - Lich King
                        - WWII Paratrooper
                        - 101 Dalmatians
                        - 8-Bit Angel
                        - Ace (One Piece)
                        - Aviator
                        - Bagheera
                        - Diablo
                        - C-3PO
                        - Qilin
                        - Crusader Zombie
                        - Daredevil
                        - Statue of David
                        - Doctor Doom
                        - White Walker
                        - Bioshock
                        - Jason Voorhees
                        - Kai’Sa
                        - Killer Croc
                        - Mechanical Scorpion
                        - Metallic Angel
                        - Spider-Venom
                        - Mystique
                        - Nathan Drake
                        - Wendingo
                        - Nautilus
                        - Nosferatu
                        - Gray NPC
                        - Orc
                        - Sans Undertale
                        - Spiderman 2099
                        - TF2 Spy
                        - Sulley
                        - The Creeper
                        - X-Ray Soldier
                        - Zeus (Disney)
                        - Zombie
                        - Eclipse
                        - Nebula
                        - Polygon
                        - Raiden
                        - Celestial
                        - Wool Beast
                        - Chibi
                        - Albert Einstein
                        - Alucard
                        - Confederate Soldier
                        - Fabric
                        - Avian Aviator
                        - FNAF
                        - Mushroom
                        - Beast
                        - Blitzcrank
                        - Captain America
                        - Crystal Knight
                        - Darkseid
                        - Dio Brando
                        - Doctor Fate
                        - Green Goblin
                        - Groot
                        - Rooster
                        - Devil
                        - Kenshiro
                        - Martian
                        - Mech Dragon
                        - Prince
                        - Pyke
                        - Robin
                        - RoboCop
                        - Samara Morgan
                        - Shiva
                        - Singed
                        - Star Trek
                        - Steampunk Captain
                        - Tyrande Whisperwind
                        - Predator
                        - Yeti
                        - Marble Sculpture
                        - Washi
                        - Woodcut
                        - Dark Reaper
                        - Mech Valkryie
                        - Renaissance Painting
                        - Renaissance Sketch
                        - Comic Batman
                        - Astronaut
                        - Dragonball Z
                        - Watercolor Painting
                        - Cinematic
                        - Optimus Prime
                        - Mario
                        - Poseidon
                        - Moss Spirits
                        - Green Lantern
                        - Detective Conan
                        - Prince of Persia
                        - King Arthur
                        - Wolverine
                        - Statue of Liberty
                        - Black Panther
                        - Iron Valor
                        - Legend of Zelda
                        - Mandalorian
                        - Aquaman
                        - Cloud Strife
                        - Samurai
                        - John Wick
                        - Freddy Krueger
                        - Hercules
                        - Spartan
                        - Shrek
                        - Solar Flare
                        - Scottish Highlander
                        - Desert Wraith
                        - Kung Fu
                        - Porcelain
                        - Molten Rock
                        - Apocalyptic Marble
                        - Ash
                        - Popeye
                        - Simpsons
                        - Liquid Metal
                        - Cave Painting
                        - Crayon
                        - Scuba Diver
                        - Vampire
                        - Miner
                        - Origami Samurai
                        - Qing Dynasty
                        - Wax
                        - Bastet
                        - Bellwether
                        - Hobbits
                        - Day of the Dead
                        - Engineer
                        - Finn
                        - Huggy Wuggy
                        - Krillin
                        - Hugging Bear
                        - Malfurion Stormrage
                        - Mickey Mouse
                        - Might Guy
                        - Nala
                        - Naruto Uzumaki
                        - Oni
                        - Piccolo
                        - Raiden (Metal Gear)
                        - Rocket Raccoon
                        - Russell (Up)
                        - Shark Gladiator
                        - The Mask
                        - The Mummy
                        - The Nun
                        - Indiana Jones
                        - Aragorn
                        - Foam
                        - Jello
                        - Dune
                        - Anubis
                        - Genghis Khan
                        - Ink Blot
                        - Ken
                        - Kratos
                        - Lara Croft
                        - Legolas
                        - Luffy
                        - Oil Slick
                        - Mech Angels
                        - Pencil Sketch
                        - Gargoyle
                        - Ink Bottle
                        - Marble Chesspieces
                        - Coral
                        - Solar Eclipse
                        - Molten Beasts
                        - Porcelain Nobles
                        - Calligraphy
                        - Paper Lantern
                        - Sandstorm Gladiator
                        - Insect
                        - Wool Giant
                        - Rusted Valor
                        - Pharaoh
                        - Paper Cut
                        - Wax Museum
                        - Blood Ink
                        - Ink Samurai
                        - Demon Hunter
                        - Spirit Fox
                        - Baroque
                        - Clouds
                        - Goblin Inventor
                        - HK-47
                        - Karl Marx
                        - Da Vinci
                        - Cracked Marble
                        - Medieval Painting
                        - Melted Wax
                        - Socrates
                        - Sumo Wrestler
                        - Postapocalyptic
                        - William Wallace
                        - Leatherface
                        - Regan MacNeil
                        - Frieza
                        - Cell
                        - Sidewalk Chalk
                        - Altair Ibn-La’Ahad
                        - American Gothic
                        - Aztec
                        - Banzai
                        - Beowulf
                        - Boba Fett
                        - Carl Fredricksen
                        - Carnage
                        - Cheetah
                        - Portal
                        - Chewbacca
                        - Thor
                        - Chucky
                        - Cinderella
                        - The Witcher
                        - Cursed Samurai
                        - Deathstroke
                        - Dieselpunk
                        - Din Djarin
                        - Donald Duck
                        - Edward Elric
                        - Joy vs. Anger
                        - Gandalf
                        - Native American
                        - Ghost Rider
                        - Gimli
                        - Girl with Pearl Earring
                        - GLaDOS
                        - Hades (Disney)
                        - Han Solo
                        - Hellboy
                        - Japanese Raijin
                        - Japanese Susanoo
                        - Jarvan
                        - Levi Ackerman
                        - John Darling
                        - Fury Road
                        - Maestro Hulk
                        - Man Bat
                        - Mike Wazowski
                        - Minotaur King
                        - Wukong
                        - Robin Hood
                        - Samus
                        - Sarah Kerrigan
                        - Shadow Phoenix
                        - Simón Bolívar
                        - The Flash
                        - Leprechaun
                        - The Thinker
                        - Thrall
                        - Tree Ent King
                        - Alien
                        - Erron Black
                        - 3D Render
                        - Airbender
                        - Android
                        - Anime Warrior
                        - Armored Knight
                        - Assassin's Creed
                        - Avatar
                        - Black Spiderman
                        - Bold Anime
                        - Celestial Skin
                        - Chinese Swordsmen
                        - Cyberpunk
                        - Cypher
                        - Dark Fantasy
                        - Future Bot
                        - Futuristic Fantasy
                        - Ghibli Anime
                        - Gundam
                        - Illustration
                        - Ink
                        - Ink Poster
                        - Jinx
                        - Knight
                        - Link
                        - Marble
                        - Mech
                        - Naruto
                        - Neon Dream
                        - No Art Style
                        - Oil Painting
                        - On Fire
                        - Painterly Anime
                        - Pixar
                        - Power Armor
                        - Power Ranger
                        - Radiant Anime
                        - Realistic Anime
                        - Realistic Pixar
                        - Retro Anime
                        - Samurai Bot
                        - Sharp Anime
                        - Soft Anime
                        - Starfield
                        - The Void
                        - Tomb Raider
                        - Underwater
                        - Van Gogh
                        - Viking
                        - Western Anime
                        - Wu Kong
                        - Wuxia Anime
                        - Zelda
                      example: 3D Render
                    version:
                      default: default
                      type: string
                      enum:
                        - v1
                        - v2
                        - v3
                        - default
                      example: default
                      description: >-
                        * `v1` - more detail, closer prompt adherence, and
                        frame-by-frame previews.

                        * `v2` - faster, more consistent, and less noisy.

                        * `v3` - consistent styling guided by a caller-supplied
                        reference image. Requires assets.initial_image_path and
                        positive width/height.

                        * `default` - use the selected art style's default
                        version, including v3.
                    prompt_type:
                      default: default
                      type: string
                      enum:
                        - default
                        - custom
                        - append_default
                      example: default
                      description: >-
                        * `default` - Use the default recommended prompt for the
                        art style.

                        * `custom` - Only use the prompt passed in the API.
                        Note: for v1, lora prompt will still be auto added to
                        apply the art style properly.

                        * `append_default` - Add the default recommended prompt
                        to the end of the prompt passed in the API.
                    prompt:
                      type: string
                      nullable: true
                      example: A cinematic scene with warm lighting
                      description: >-
                        The prompt used for the video. Prompt is required if
                        `prompt_type` is `custom` or `append_default`. If
                        `prompt_type` is `default`, then the `prompt` value
                        passed will be ignored.
                    model:
                      default: default
                      type: string
                      enum:
                        - Dreamshaper
                        - Absolute Reality
                        - Flat 2D Anime
                        - Soft Anime
                        - Kaywaii
                        - Western Anime
                        - 3D Anime
                        - Default
                        - default
                      example: default
                      x-sideko-enum-names:
                        Default: DefaultV3
                        default: Default
                      description: >-
                        * `Dreamshaper` - a good all-around model that works for
                        both animations as well as realism.

                        * `Absolute Reality` - better at realism, but you'll
                        often get similar results with Dreamshaper as well.

                        * `Flat 2D Anime` - best for a flat illustration style
                        that's common in most anime.

                        * `Default` - the v3 model.

                        * `default` - use the default recommended model for the
                        selected art style.
                  required:
                    - art_style
                assets:
                  type: object
                  properties:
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
                    initial_image_path:
                      type: string
                      minLength: 1
                      description: >-
                        Required for v3: an uploaded reference image path, or a
                        completed image output owned by you. The caller supplies
                        this image; the API does not generate it.
                      example: api-assets/id/reference.png
                  required:
                    - video_source
                  description: >-
                    Provide the assets for video-to-video. For video, The
                    `video_source` field determines whether `video_file_path` or
                    `youtube_url` field is used
                  example:
                    video_source: file
                    video_file_path: api-assets/id/1234.mp4
              required:
                - start_seconds
                - end_seconds
                - style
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
            res = client.v1.video_to_video.generate(
                assets={"video_file_path": "/path/to/1234.mp4", "video_source": "file"},
                end_seconds=5.0,
                start_seconds=0.0,
                style={
                    "art_style": "3D Render",
                    "model": "default",
                    "prompt": "A cinematic scene with warm lighting",
                    "prompt_type": "default",
                    "version": "default",
                },
                fps=30.0,
                fps_resolution="HALF",
                height=704,
                name="My Video To Video video",
                width=1024,
                wait_for_completion=True,
                download_outputs=True,
                download_directory="."
            )
        - lang: javascript
          source: >-
            import { Client } from "magic-hour";


            const client = new Client({ token: process.env["MAGIC_HOUR_API_KEY"]
            });

            const res = await client.v1.videoToVideo.generate(
              {
                assets: { videoFilePath: "/path/to/1234.mp4", videoSource: "file" },
                endSeconds: 5.0,
                fpsResolution: "HALF",
                name: "Video To Video video",
                startSeconds: 0.0,
                style: {
                  artStyle: "3D Render",
                  model: "default",
                  prompt: "string",
                  promptType: "default",
                  version: "default",
                },
              },
              {
                waitForCompletion: true,
                downloadOutputs: true,
                downloadDirectory: ".",
              },
            );
        - lang: go
          source: "package main\n\nimport (\n\tos \"os\"\n\n\tsdk \"github.com/magichourhq/magic-hour-go/client\"\n\tnullable \"github.com/magichourhq/magic-hour-go/nullable\"\n\tvideo_to_video \"github.com/magichourhq/magic-hour-go/resources/v1/video_to_video\"\n\ttypes \"github.com/magichourhq/magic-hour-go/types\"\n)\n\nfunc main() {\n\tclient := sdk.NewClient(\n\t\tsdk.WithBearerAuth(os.Getenv(\"MAGIC_HOUR_API_KEY\")),\n\t)\n\tres, err := client.V1.VideoToVideo.Create(video_to_video.CreateRequest{\n\t\tAssets: types.V1VideoToVideoCreateBodyAssets{\n\t\t\tVideoFilePath: nullable.NewValue(\"api-assets/id/1234.mp4\"),\n\t\t\tVideoSource:   types.V1VideoToVideoCreateBodyAssetsVideoSourceEnumFile,\n\t\t},\n\t\tEndSeconds:    5.0,\n\t\tFps:           nullable.NewValue(30.0),\n\t\tFpsResolution: nullable.NewValue(types.V1VideoToVideoCreateBodyFpsResolutionEnumHalf),\n\t\tHeight:        nullable.NewValue(704),\n\t\tName:          nullable.NewValue(\"My Video To Video video\"),\n\t\tStartSeconds:  0.0,\n\t\tStyle: types.V1VideoToVideoCreateBodyStyle{\n\t\t\tArtStyle:   types.V1VideoToVideoCreateBodyStyleArtStyleEnum3dRender,\n\t\t\tModel:      nullable.NewValue(types.V1VideoToVideoCreateBodyStyleModelEnumDefault),\n\t\t\tPrompt:     nullable.NewValue(\"A cinematic scene with warm lighting\"),\n\t\t\tPromptType: nullable.NewValue(types.V1VideoToVideoCreateBodyStylePromptTypeEnumDefault),\n\t\t\tVersion:    nullable.NewValue(types.V1VideoToVideoCreateBodyStyleVersionEnumDefault),\n\t\t},\n\t\tWidth: nullable.NewValue(1024),\n\t})\n}"
        - lang: rust
          source: |-
            let client = magic_hour::Client::default()
                .with_bearer_auth(&std::env::var("MAGIC_HOUR_API_KEY").unwrap());
            let res = client
                .v1()
                .video_to_video()
                .create(magic_hour::resources::v1::video_to_video::CreateRequest {
                    assets: magic_hour::models::V1VideoToVideoCreateBodyAssets {
                        video_file_path: Some("api-assets/id/1234.mp4".to_string()),
                        video_source: magic_hour::models::V1VideoToVideoCreateBodyAssetsVideoSourceEnum::File,
                        ..Default::default()
                    },
                    end_seconds: 5.0,
                    fps: Some(30.0),
                    fps_resolution: Some(
                        magic_hour::models::V1VideoToVideoCreateBodyFpsResolutionEnum::Half,
                    ),
                    height: magic_hour::Patch::new(704),
                    name: Some("My Video To Video video".to_string()),
                    start_seconds: 0.0,
                    style: magic_hour::models::V1VideoToVideoCreateBodyStyle {
                        art_style: magic_hour::models::V1VideoToVideoCreateBodyStyleArtStyleEnum::Enum3dRender,
                        model: Some(
                            magic_hour::models::V1VideoToVideoCreateBodyStyleModelEnum::Default,
                        ),
                        prompt: magic_hour::Patch::new(
                            "A cinematic scene with warm lighting".to_string(),
                        ),
                        prompt_type: Some(
                            magic_hour::models::V1VideoToVideoCreateBodyStylePromptTypeEnum::Default,
                        ),
                        version: Some(
                            magic_hour::models::V1VideoToVideoCreateBodyStyleVersionEnum::Default,
                        ),
                    },
                    width: magic_hour::Patch::new(1024),
                })
                .await;
        - lang: curl
          source: |-
            curl --request POST \
                 --url https://api.magichour.ai/v1/video-to-video \
                 --header 'accept: application/json' \
                 --header "authorization: Bearer $MAGIC_HOUR_API_KEY" \
                 --header 'content-type: application/json' \
                 --data '
            {
              "name": "My Video To Video video",
              "start_seconds": 0,
              "end_seconds": 5,
              "height": 704,
              "fps": 30,
              "width": 1024,
              "fps_resolution": "HALF",
              "style": {
                "art_style": "3D Render",
                "version": "default",
                "prompt_type": "default",
                "prompt": "A cinematic scene with warm lighting",
                "model": "default"
              },
              "assets": {
                "video_source": "file",
                "video_file_path": "api-assets/id/1234.mp4"
              }
            }
            '
        - lang: php
          source: |-
            <?php

            $curl = curl_init();

            curl_setopt_array($curl, [
              CURLOPT_URL => "https://api.magichour.ai/v1/video-to-video",
              CURLOPT_RETURNTRANSFER => true,
              CURLOPT_ENCODING => "",
              CURLOPT_MAXREDIRS => 10,
              CURLOPT_TIMEOUT => 30,
              CURLOPT_HTTP_VERSION => CURL_HTTP_VERSION_1_1,
              CURLOPT_CUSTOMREQUEST => "POST",
              CURLOPT_POSTFIELDS => json_encode([
                'name' => 'My Video To Video video',
                'start_seconds' => 0,
                'end_seconds' => 5,
                'height' => 704,
                'fps' => 30,
                'width' => 1024,
                'fps_resolution' => 'HALF',
                'style' => [
                    'art_style' => '3D Render',
                    'version' => 'default',
                    'prompt_type' => 'default',
                    'prompt' => 'A cinematic scene with warm lighting',
                    'model' => 'default'
                ],
                'assets' => [
                    'video_source' => 'file',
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
            Unirest.post("https://api.magichour.ai/v1/video-to-video")
              .header("accept", "application/json")
              .header("content-type", "application/json")
              .header("authorization", "Bearer <token>")
              .body("{\"name\":\"My Video To Video video\",\"start_seconds\":0,\"end_seconds\":5,\"height\":704,\"fps\":30,\"width\":1024,\"fps_resolution\":\"HALF\",\"style\":{\"art_style\":\"3D Render\",\"version\":\"default\",\"prompt_type\":\"default\",\"prompt\":\"A cinematic scene with warm lighting\",\"model\":\"default\"},\"assets\":{\"video_source\":\"file\",\"video_file_path\":\"api-assets/id/1234.mp4\"}}")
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