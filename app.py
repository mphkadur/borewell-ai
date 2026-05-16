import streamlit as st
from openai import OpenAI
st.write("NEW CODE RUNNING")
import base64
from PIL import Image, ImageDraw
from io import BytesIO

client = OpenAI(
    api_key=st.secrets["OPENAI_API_KEY"]
)

st.set_page_config(
    page_title="AI Groundwater Intelligence System",
    layout="wide"
)

st.title("AI Groundwater Intelligence System")

gps_input = st.text_area(
    "Paste GPS Location Text or Coordinates"
)

latitude = ""
longitude = ""

if gps_input:

    if "q=" in gps_input:

        try:
            coords_part = gps_input.split("q=")[1]
            coords = coords_part.split()[0]

            parts = coords.split(",")

            latitude = parts[0].strip()
            longitude = parts[1].strip()

            st.success(
                f"Coordinates Extracted: {latitude}, {longitude}"
            )

        except:
            st.error("Could not extract coordinates")

    else:

        try:
            parts = gps_input.split(",")

            latitude = parts[0].strip()
            longitude = parts[1].strip()

            st.success(
                f"Coordinates Extracted: {latitude}, {longitude}"
            )

        except:
            st.error("Invalid coordinate format")

col1, col2, col3 = st.columns(3)

with col1:
    bhuvan_file = st.file_uploader(
        "Upload Bhuvan Screenshot",
        type=["png", "jpg", "jpeg"]
    )

with col2:
    google_earth_file = st.file_uploader(
        "Upload Google Earth Screenshot",
        type=["png", "jpg", "jpeg"]
    )

with col3:
    dishaank_file = st.file_uploader(
        "Upload Dishaank Boundary Screenshot",
        type=["png", "jpg", "jpeg"]
    )

if bhuvan_file and google_earth_file and dishaank_file:

    st.subheader("Uploaded Images")

    img_col1, img_col2, img_col3 = st.columns(3)

    with img_col1:
        st.image(bhuvan_file)

    with img_col2:
        st.image(google_earth_file)

    with img_col3:
        st.image(dishaank_file)

    if st.button("Analyze Groundwater Potential"):

        with st.spinner("Analyzing terrain and groundwater indicators..."):

            bhuvan_image = Image.open(
                bhuvan_file
            ).convert("RGB")

            google_image = Image.open(
                google_earth_file
            ).convert("RGB")

            dishaank_image = Image.open(
                dishaank_file
            ).convert("RGB")

            bhuvan_buffer = BytesIO()
            google_buffer = BytesIO()
            dishaank_buffer = BytesIO()

            bhuvan_image.save(
                bhuvan_buffer,
                format="JPEG"
            )

            google_image.save(
                google_buffer,
                format="JPEG"
            )

            dishaank_image.save(
                dishaank_buffer,
                format="JPEG"
            )

            bhuvan_base64 = base64.b64encode(
                bhuvan_buffer.getvalue()
            ).decode("utf-8")

            google_base64 = base64.b64encode(
                google_buffer.getvalue()
            ).decode("utf-8")

            dishaank_base64 = base64.b64encode(
                dishaank_buffer.getvalue()
            ).decode("utf-8")

            response = client.chat.completions.create(
                model="gpt-4.1",
                messages=[
                    {
                        "role": "user",
                        "content": [

                            {
                                "type": "text",
                                "text": f"""
You are an expert hydrogeologist and groundwater analyst.

Analyze the uploaded Bhuvan Bhujal, Google Earth and Dishaank screenshots together.

Target Coordinates:
Latitude: {latitude}
Longitude: {longitude}

Use Dishaank screenshot as exact land boundary reference.

IMPORTANT:
Suggest borewell zone ONLY within highlighted land parcel.

STRICT EVALUATION FACTORS:
1. Vegetation density
2. Drainage convergence
3. Terrain slope
4. Surface moisture clues
5. Terrain depression indicators
6. Geological recharge patterns

Tasks:
1. Analyze groundwater potential
2. Suggest best borewell region
3. Mention movement direction
4. Identify terrain and drainage clues
5. Mention risk factors
6. Suggest drilling depth
7. Give groundwater score out of 10
8. Mention confidence level

Return concise and practical output.

FORMAT:

Groundwater Score: X/10

Recommended Movement:
- Example: Southwest region appears better

Suggested Borewell Zone:
- Short location clue

Suggested Borewell Depth:
- Estimated depth

Confidence Level:
- Low / Medium / High

Key Factors:
- Factor 1
- Factor 2
- Factor 3

Detailed Explanation:
Provide detailed reasoning below.
"""
                            },

                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{bhuvan_base64}"
                                }
                            },

                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{google_base64}"
                                }
                            },

                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{dishaank_base64}"
                                }
                            }

                        ]
                    }
                ]
            )

            result = response.choices[0].message.content

            marked_image = google_image.copy()

            draw = ImageDraw.Draw(marked_image)

            width, height = marked_image.size

            x = width // 2
            y = height // 2

            result_lower = result.lower()

            if "southwest" in result_lower:
                x = width // 3
                y = height * 2 // 3

            elif "southeast" in result_lower:
                x = width * 2 // 3
                y = height * 2 // 3

            elif "northwest" in result_lower:
                x = width // 3
                y = height // 3

            elif "northeast" in result_lower:
                x = width * 2 // 3
                y = height // 3

            draw.ellipse(
                (x - 20, y - 20, x + 20, y + 20),
                outline="red",
                width=5
            )

            st.success("Analysis Completed")

            st.subheader("Suggested Borewell Point")

            st.image(marked_image)

            lines = result.split("\n")

            summary = []
            details = []

            detail_mode = False

            for line in lines:

                if "Detailed Explanation:" in line:
                    detail_mode = True

                if detail_mode:
                    details.append(line)
                else:
                    summary.append(line)

            st.subheader("Quick Summary")

            for item in summary:
                if item.strip():
                    st.write(item)

            with st.expander("View Detailed Analysis"):

                for item in details:
                    if item.strip():
                        st.write(item)