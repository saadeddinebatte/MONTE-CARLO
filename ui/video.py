# Background video
def set_video_background(video_path):

    with open(video_path, "rb") as video_file:
        video_base64 = base64.b64encode(
            video_file.read()
        ).decode()

    video_html = f"""
    <style>

    /* Video background */
    #background-video {{
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        object-fit: cover;
        z-index: -2;
    }}

    /* Dark overlay */
    .stApp {{
        background: transparent;
    }}

    .stApp::before {{
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(5, 12, 25, 0.75);
        z-index: -1;
    }}

    </style>

    <video autoplay muted loop playsinline id="background-video">
        <source src="data:video/mp4;base64,{video_base64}"
                type="video/mp4">
    </video>
    """

    st.markdown(video_html, unsafe_allow_html=True)

set_video_background("ui/background.mp4")