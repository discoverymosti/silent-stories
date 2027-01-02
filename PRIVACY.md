# Privacy Policy: Silent Stories Uploader

_Last updated: 2 January 2027 (the figures the tool reads from YouTube are named)_

Silent Stories Uploader is a personal automation tool operated by the owner of the
DiscoveryMosti YouTube channel. It is used only by its owner to upload videos to their own channel.

**Data accessed.** With the owner's permission (Google OAuth), the tool uses the YouTube Data API
to upload videos, set thumbnails and read the owner's own channel name and the view counts of the
owner's own videos. With the same permission it reads the channel's own figures from the YouTube
Analytics API (how long videos are watched, and whether the channel earns), to choose better ideas
and to decide whether paid services may be used. It does not access any other user's data.

**Social platforms.** With the owner's permission, the tool also publishes the same videos to the
owner's own Facebook Page and linked Instagram professional account (Meta Graph API) and posts a
link on the owner's X account (X API). It only creates posts on these accounts and reads their
names/IDs to confirm the connection.

**Data storage.** The OAuth client credentials are stored as encrypted GitHub Actions secrets.
The YouTube refresh token is stored either as a GitHub Actions secret or as an AES-256 encrypted
file in the repository that can only be decrypted with the client secret held in those secrets.
The Facebook Page token is stored the same way (AES-256 encrypted file, key in GitHub secrets);
X keys are GitHub Actions secrets. No personal data is collected, sold or shared with third parties.

**Revoking access.** Access can be revoked at any time at https://myaccount.google.com/permissions.

## Data deletion

The tool stores no data about any user other than its owner. To delete everything it holds:

1. **Facebook and Instagram:** remove the app at Facebook → Settings & privacy → Settings →
   **Business integrations** (or **Apps and websites**) → select the app → **Remove**. This revokes the
   Page token at once; the encrypted copy in the repository (`meta_token.enc`) can then no longer be
   used, and the owner deletes the file.
2. **Google / YouTube:** remove the app at https://myaccount.google.com/permissions and delete
   `yt_token.enc` from the repository.
3. **X:** revoke the app at X → Settings → Security and account access → Apps and sessions.

Posts already published stay on the owner's own accounts until the owner deletes them there.
Questions: open an issue at https://github.com/discoverymosti/silent-stories/issues.

**Google API Services.** Use of information received from Google APIs adheres to the
[Google API Services User Data Policy](https://developers.google.com/terms/api-services-user-data-policy),
including the Limited Use requirements. This tool uses YouTube API Services; see the
[YouTube Terms of Service](https://www.youtube.com/t/terms) and
[Google Privacy Policy](https://policies.google.com/privacy).

**Contact.** discoverymosti@gmail.com
