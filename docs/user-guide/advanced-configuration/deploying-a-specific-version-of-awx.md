#### Deploying a specific version of Ascender

Ascender is two images, one for each deployment: `ascender-web` serves the API
and the user interface, `ascender-task` runs the jobs. The migration Job, which
creates or checks the database schema and seeds a new deployment, runs the web
image too.

| Name                          | Description                                    | Default                                        |
| ----------------------------- | ---------------------------------------------- | ---------------------------------------------- |
| image                         | Path of the web image to pull                  | ghcr.io/ctrliq/ascender/ascender-web           |
| image_version                 | Version of the web and task images             | value of DEFAULT_AWX_VERSION or latest         |
| task_image                    | Path of the task image to pull                 | ghcr.io/ctrliq/ascender/ascender-task          |
| task_image_version            | Version of the task image, when it differs     | image_version                                  |
| image_pull_policy             | The pull policy to adopt                       | IfNotPresent                                   |
| image_pull_secrets            | The pull secrets to use                        | None                                           |
| ee_images                     | A list of EEs to register                      | ghcr.io/ctrliq/ascender-ee:latest              |
| control_plane_ee_image        | Image version to pull                          | ghcr.io/ctrliq/ascender-ee:latest              |
| init_container_image          | Path of the image to pull                      | ghcr.io/ctrliq/ascender-ee                     |
| init_container_image_version  | Image version to pull                          | latest                                         |
| init_projects_container_image | Image version to pull                          | quay.io/centos/centos:stream9                  |

`image_version` by itself pins both images where they are published. A
`task_image` left unset follows an `image` whose path ends in `ascender-web`,
so a mirror that keeps the two side by side needs only `image`:

```yaml
---
spec:
  ...
  image: myorg/mirror/ascender-web
  image_version: 26.0.0
  image_pull_policy: Always
  image_pull_secrets:
    - pull_secret_name
  ee_images:
    - name: my-custom-awx-ee
      image: myorg/my-custom-awx-ee
  control_plane_ee_image: myorg/my-custom-awx-ee:latest
  init_container_image: myorg/my-custom-awx-ee
  init_container_image_version: latest
  init_projects_container_image: myorg/my-mirrored-centos:stream9
```

The operator refuses, before changing anything, an `image_version` older than
26.0.0 and an `image` that is the Python application (a path ending in
`/ascender`): a deployment whose spec still pins the single Python image keeps
running as it is until the pin is removed or moved to the new images. See
[Moving to the web and task containers](../../upgrade/python-to-go.md).

**Note**: `DEFAULT_AWX_VERSION` is a build argument of the operator image. For the current defaults, check [roles/installer/defaults/main.yml](https://github.com/ctrliq/ascender-operator/blob/devel/roles/installer/defaults/main.yml).
