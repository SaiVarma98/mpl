let photoURL = "";

const form = document.getElementById("form");
const photo = document.getElementById("photo");
const preview = document.getElementById("preview");

photo.addEventListener("change", async () => {

    const file = photo.files[0];

    if (!file) return;

    // Validate image type
    const allowed = [
        "image/jpeg",
        "image/jpg",
        "image/png"
    ];

    if (!allowed.includes(file.type)) {

        alert(
            "Only JPG, JPEG and PNG files are allowed."
        );

        photo.value = "";

        return;

    }

    // Show preview immediately
    preview.src = URL.createObjectURL(file);

    const playerName =

        document
        .getElementById("name")
        .value
        .trim()
        .toLowerCase()
        .replace(/\s+/g, "_")

        ||

        "player";

    const extension =

        file.name
        .split(".")
        .pop()
        .toLowerCase();

    const filename =

        `${Date.now()}_${playerName}.${extension}`;

    try {

        // Request pre-signed URL

        const response = await fetch(

            "/generate-upload-url",

            {

                method: "POST",

                headers: {

                    "Content-Type":
                        "application/json"

                },

                body: JSON.stringify({

                    filename,

                    content_type:

                        file.type

                })

            }

        );

        const data =

            await response.json();

        console.log(

            "Presigned URL:",

            data

        );

        if (!data.success) {

            throw new Error(

                data.message ||

                "Unable to create upload URL"

            );

        }

        // Upload image to S3

        const upload = await fetch(

            data.upload_url,

            {

                method: "PUT",

                body: file

            }

        );

        if (!upload.ok) {

            throw new Error(

                `Upload failed (${upload.status})`

            );

        }

        photoURL = data.photo_url;

        console.log(

            "Uploaded Successfully",

            photoURL

        );

    }

    catch (err) {

        console.error(err);

        alert(

            "Image upload failed.\n\n"

            +

            err.message

        );

    }

});

form.addEventListener(

    "submit",

    async (e) => {

        e.preventDefault();

        if (!photoURL) {

            alert(

                "Please upload a player photo."

            );

            return;

        }

        const payload = {

            name:

                document
                .getElementById("name")
                .value,

            age:

                parseInt(

                    document
                    .getElementById("age")
                    .value

                ),

            tshirt_size:

                document
                .getElementById("size")
                .value,

            skill:

                document
                .getElementById("skill")
                .value,

            handedness:

                document
                .getElementById("hand")
                .value,

            availability:

                document
                .getElementById("availability")
                .checked,

            photo_url:

                photoURL

        };

        try {

            const response = await fetch(

                "/register",

                {

                    method: "POST",

                    headers: {

                        "Content-Type":

                            "application/json"

                    },

                    body:

                        JSON.stringify(

                            payload

                        )

                }

            );

            const result =

                await response.json();

            if (

                result.success

            ) {

                alert(

`Registration Submitted Successfully

Welcome to MPL – Mana Vuru Premier League Season 2`

                );

                window.location.reload();

            }

            else {

                alert(

                    result.message

                );

            }

        }

        catch (err) {

            console.error(

                err

            );

            alert(

                "Registration failed"

            );

        }

    }

);