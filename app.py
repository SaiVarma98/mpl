from flask import Flask, render_template, request, jsonify
import boto3
import json
import os
from datetime import datetime
from botocore.config import Config

app = Flask(__name__)

# ==========================
# AWS CONFIG
# ==========================

AWS_ACCESS_KEY = "AKIAY5N3P6AKZD2YKZOO"
AWS_SECRET_KEY = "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"

REGION = "ap-south-2"
BUCKET = "mpl-players-images"

s3 = boto3.client(
    "s3",

    aws_access_key_id=AWS_ACCESS_KEY,

    aws_secret_access_key=AWS_SECRET_KEY,

    region_name=REGION,

    config=Config(

        signature_version="s3v4",

        s3={

            "addressing_style": "virtual"

        }

    )

)

# ==========================
# HELPERS
# ==========================

def load_players():

    if os.path.exists("registrations.json"):

        with open("registrations.json", "r") as f:

            try:
                return json.load(f)

            except:

                return []

    return []


def save_players(players):

    with open("registrations.json", "w") as f:

        json.dump(

            players,

            f,

            indent=4

        )


# ==========================
# ROUTES
# ==========================

@app.route("/")
def home():

    return render_template(

        "index.html"

    )


# ==========================
# GENERATE PRESIGNED URL
# ==========================

@app.route(

    "/generate-upload-url",

    methods=["POST"]

)

def generate_upload_url():

    try:

        data = request.json

        filename = data["filename"]

        key = f"players/{filename}"

        upload_url = s3.generate_presigned_url(

            "put_object",

            Params={

                "Bucket": BUCKET,

                "Key": key

            },

            ExpiresIn=300

        )

        photo_url = (

            f"https://{BUCKET}.s3."

            f"{REGION}.amazonaws.com/{key}"

        )

        return jsonify({

            "success": True,

            "upload_url": upload_url,

            "photo_url": photo_url

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "message": str(e)

        }), 500


# ==========================
# REGISTER PLAYER
# ==========================

@app.route(

    "/register",

    methods=["POST"]

)

def register():

    try:

        data = request.json

        players = load_players()

        player = {

            "id":

                len(players) + 1,

            "name":

                data.get("name"),

            "age":

                int(data.get("age")),

            "tshirt_size":

                data.get(

                    "tshirt_size"

                ),

            "skill":

                data.get(

                    "skill"

                ),

            "handedness":

                data.get(

                    "handedness"

                ),

            "availability":

                data.get(

                    "availability",

                    False

                ),

            "photo_url":

                data.get(

                    "photo_url"

                ),

            "created_at":

                datetime.utcnow()

                .isoformat()

        }

        players.append(

            player

        )

        save_players(

            players

        )

        return jsonify({

            "success": True,

            "message":

                "Registration Submitted Successfully",

            "player":

                player

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "message":

                str(e)

        }), 500


# ==========================
# GET PLAYERS
# ==========================

@app.route("/players")

def players():

    return jsonify(

        load_players()

    )


# ==========================
# DELETE PLAYER
# ==========================

@app.route(

    "/delete/<int:player_id>",

    methods=["DELETE"]

)

def delete_player(player_id):

    players = load_players()

    players = [

        p

        for p in players

        if p["id"] != player_id

    ]

    save_players(

        players

    )

    return jsonify({

        "success": True

    })


# ==========================
# HEALTH CHECK
# ==========================

@app.route("/health")

def health():

    return jsonify({

        "status": "ok",

        "service":

            "MPL Registration API"

    })


# ==========================
# TEST S3
# ==========================

@app.route("/test-upload")

def test_upload():

    try:

        s3.put_object(

            Bucket=BUCKET,

            Key="players/test.txt",

            Body=b"hello mpl"

        )

        return jsonify({

            "success": True,

            "message":

                "S3 upload successful"

        })

    except Exception as e:

        return jsonify({

            "success": False,

            "error":

                str(e)

        })


# ==========================
# MAIN
# ==========================

if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000,

        debug=True

    )