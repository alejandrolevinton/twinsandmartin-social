# Twins & Martin Group: social post images

Images for Twins & Martin Group's Instagram and LinkedIn posts, scheduled through Buffer.
Buffer downloads each image from its public link, for example:

https://raw.githubusercontent.com/alejandrolevinton/twinsandmartin-social/main/posts/day-01-new-website.png

- `posts/day-NN-<product>.png`: one 1080x1350 image per post (Day NN of the posting plan).
- The website address is twinsandmartin.com.
- The designs live on the "Twins & Martin Social Posts" canvas in Claude; images are rendered
  with `social-tools/render_post.py` in the website repository.

## PSL Imaging

`psl-imaging/` holds PSL Imaging's Instagram and LinkedIn post images, also scheduled through Buffer:

- `psl-imaging/posts/YYYY-MM-DD-<topic>.jpg`: one 1080x1350 image per post, named by posting date.
- `psl-imaging/assets/`: the PSL Imaging logo, real photos of the clinic (from its Google Business
  Profile), and the Montserrat and Open Sans fonts (SIL Open Font License, see the OFL files).
- `psl-imaging/tools/render_post.py`: renders artboards from the "PSL Imaging sample Instagram post"
  canvas in Claude to JPEGs; `blobs.json` maps the canvas's pictures to the files in `assets/`.
