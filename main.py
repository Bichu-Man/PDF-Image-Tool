import streamlit as st
import fitz
import io
from PIL import Image
import os, sys

def get_file_path(filename):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, filename)
    return filename

st.set_page_config(page_title="Bichu Muhafiz", page_icon=get_file_path("logo.jpg"), layout="wide")
#All data is processed in RAM and vaporized upon exit.
#[server]
#maxUploadSize = 2000

st.markdown("""
    <style>
    .stApp {
        background-color: #0E1117;
    }
    [data-testid="stSidebar"] {
        background-color: #262730;
    }
    h1, h1 a {
        color: #ff3232 
    }
    p, li, label, .stMarkdown {
        color: #FAFAFA
    }
    div.stButton > button {
        background-color: #ff3232 
        color: white 
        border: none;
        border-radius: 8px;
        font-weight: bold;
    }
    div.stButton > button:hover {
        background-color: #b30000 
        color: white 
    }
    </style>
""", unsafe_allow_html=True)


st.markdown(f"""
    <h1 style='display: inline;'>
        <a href='.' target='_self' style='text-decoration: none; color: #ff3232;'>
            Bichu Prod 
        </a>
    </h1>
""", unsafe_allow_html=True)


choice = st.sidebar.radio("NAvigation", [
    "Home",
    "PDF: Merger",        
    "PDF: Splitter",
    "PDF: Compressor",
    "IMG: To PDF",        
    "IMG: Compressor",
    "IMG: Converter"
])
if choice == "Home":
    st.write("Welcome...")
    st.info("Running Locally - No Transmission")

elif choice == "PDF: Merger":

    st.header("Merging PDFs")
    st.info("Upload two or more pdfs to combine :)")

    uploaded_file = st.file_uploader("Drop Multiple files here", accept_multiple_files = True, type = "pdf" )

    if uploaded_file and st.button("Merge Files"):
        merged_doc = fitz.open()    

        for file in uploaded_file:
            file_byte = file.read()

            with fitz.open(stream=file_byte, filetype="pdf") as source_doc:
                merged_doc.insert_pdf(source_doc)

        output_buffer = io.BytesIO()
        merged_doc.save(output_buffer)
        output_buffer.seek(0)

        st.success("Files merged successfully!")
        st.download_button(
            label="Download Merged PDF",
            data=output_buffer,
            file_name="merged_private.pdf",
                        
            mime="application/pdf"
            )


elif choice == "PDF: Splitter":
    st.header("Split PDF")
    st.info("Extract specific pages from your PDF")

    uploaded_file = st.file_uploader("Upload PDF to split", type="pdf")

    if uploaded_file:
        file_bytes = uploaded_file.read()
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        
        st.write(f"**Total Pages:** {len(doc)}")

        col1, col2 = st.columns(2)
        
        with col1:
            start_page = st.number_input("Start Page", min_value=1, max_value=len(doc), value=1)
        
        with col2:
            end_page = st.number_input("End Page", min_value=1, max_value=len(doc), value=len(doc))

        if st.button("Extract Pages"):
            if start_page > end_page:
                st.error("Start page cannot be after End page!")
            else:
                new_doc = fitz.open()
                
                new_doc.insert_pdf(doc, from_page=start_page-1, to_page=end_page-1)
                
                output_buffer = io.BytesIO()
                new_doc.save(output_buffer)
                output_buffer.seek(0)
                
                st.success("Pages extracted!")
                st.download_button(
                    label="Download Extracted PDF",
                    data=output_buffer,
                    file_name="extracted_pages.pdf",
                    mime="application/pdf"
                )

elif choice == "PDF: Compressor":
    st.header("Compress PDF")
    st.info("Choose your compression strength.")

    uploaded_file = st.file_uploader("Upload PDF", type="pdf")
    
    compression_level = st.selectbox("Compression Level", ["Soft (Lossless)", "Medium (150 DPI)", "Strong (72 DPI)"])

    if uploaded_file and st.button("Compress PDF"):
        
    
        original_doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        output_buffer = io.BytesIO()
        original_size = uploaded_file.size
        
        st.write("Processing... this might take a second.")
        
        
        if compression_level == "Soft (Lossless)":
            original_doc.save(output_buffer, garbage=4, deflate=True)
            
      
        else:
            compressed_doc = fitz.open()
            dpi = 72 if compression_level == "Strong (72 DPI)" else 150
            
            progress_bar = st.progress(0)
            total_pages = len(original_doc)
            
            for page_num, page in enumerate(original_doc):
                pix = page.get_pixmap(dpi=dpi)
                
                img_pdf_bytes = pix.pdf()
                img_doc = fitz.open("pdf", img_pdf_bytes)
                
                compressed_doc.insert_pdf(img_doc)
                
                progress_bar.progress((page_num + 1) / total_pages)
                
            compressed_doc.save(output_buffer)

        output_buffer.seek(0)
        new_size = output_buffer.getbuffer().nbytes
        
        ratio = 1 - (new_size / original_size)
        saved_size = (original_size - new_size) / 1024
        
        if new_size < original_size:
            st.success(f"Compressed! Reduced by {ratio:.0%} ({saved_size:.2f} KB saved).")
            st.download_button("Download Compressed PDF", output_buffer, "compressed.pdf", "application/pdf")
        else:
            st.warning("Could not compress further. The file is already optimized.")
            st.download_button("Download Anyway", output_buffer, "processed.pdf", "application/pdf")


elif choice == "IMG: To PDF":
    st.header("Image to PDF")
    st.info("Bach Kay")

    uploaded_images = st.file_uploader("Upload Images", accept_multiple_files=True, type=["jpg", "png", "jpeg"])

    if uploaded_images and st.button("Convert to PDF"):
        doc = fitz.open()  

        for img_file in uploaded_images:
            img_bytes = img_file.read()
            
            with fitz.open(stream=img_bytes, filetype="image") as img_doc:
                pdf_bytes = img_doc.convert_to_pdf()
                
                pdf_page = fitz.open("pdf", pdf_bytes)
                
                doc.insert_pdf(pdf_page)

        output_buffer = io.BytesIO()
        doc.save(output_buffer)
        output_buffer.seek(0)

        st.success("Images converted successfully!")
        st.download_button(
            label="Download PDF", 
            data=output_buffer, 
            file_name="converted_images.pdf", 
            mime="application/pdf"
        )


elif choice == "IMG: Compressor":
    st.header("Image Compressor")

    uploaded_image = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])

    if uploaded_image:
        st.image(uploaded_image, caption="Original Image", width=300)
        
        uploaded_image.seek(0, 2)
        original_size = uploaded_image.tell() / 1024
        uploaded_image.seek(0)
        st.write(f"**Original Size:** {original_size:.2f} KB")

        quality_val = st.slider("Compression Quality (Lower = Smaller)", 10, 95, 60)

        if st.button("Compress Image"):
            img = Image.open(uploaded_image)
            output_buffer = io.BytesIO()

            if img.mode == "RGBA":
                white_bg = Image.new("RGB", img.size, (255, 255, 255))
                white_bg.paste(img, mask=img.split()[3])
                img = white_bg
            
            img.save(output_buffer, format="JPEG", quality=quality_val, optimize=True)
            
            output_buffer.seek(0)
            compressed_size = output_buffer.getbuffer().nbytes / 1024
            
            savings = original_size - compressed_size
            if savings > 0:
                st.success(f"Compressed! New Size: {compressed_size:.2f} KB (Saved {savings:.2f} KB)")
            else:
                st.info(f"New Size: {compressed_size:.2f} KB")

            st.download_button(
                label="Download Compressed Image", 
                data=output_buffer, 
                file_name="compressed_image.jpg", 
                mime="image/jpeg"
            )


elif choice == "IMG: Converter":
    st.header("Image Converter")
    st.info("Translate your images between formats.")

    uploaded_image = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg", "webp"])

    if uploaded_image:
        st.image(uploaded_image, caption="Original", width=300)
        
        to_format = st.selectbox("Convert to:", ["PNG", "JPEG", "WEBP"])
        
        if st.button(f"Convert to {to_format}"):
            img = Image.open(uploaded_image)
            output_buffer = io.BytesIO()

            if to_format == "JPEG" and img.mode == "RGBA":
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3]) 
                img = background

            img.save(output_buffer, format=to_format)
            output_buffer.seek(0)
            
            ext = to_format.lower()
            st.success(f"Transmuted to {to_format}!")
            st.download_button(f"Download .{ext}", output_buffer, f"converted.{ext}", f"image/{ext}")


