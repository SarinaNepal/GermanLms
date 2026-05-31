import cloudinary.uploader


# Map resource types to Cloudinary resource types
CLOUDINARY_RESOURCE_TYPE_MAP = {
    'pdf': 'raw',
    'audio': 'video',  # Cloudinary uses 'video' for audio too
    'image': 'image',
}


def upload_to_cloudinary(file, resource_type, title):
    """
    Upload a file to Cloudinary and return (file_url, public_id)
    resource_type: 'pdf' | 'audio' | 'image'
    """
    cloudinary_type = CLOUDINARY_RESOURCE_TYPE_MAP.get(resource_type, 'raw')

    result = cloudinary.uploader.upload(
        file,
        resource_type=cloudinary_type,
        folder=f"deutschweg/{resource_type}s",
        public_id=f"{title.replace(' ', '_').lower()}",
        overwrite=False,
        unique_filename=True,
        access_mode="public",  # add this

    )

    return result['secure_url'], result['public_id']


def delete_from_cloudinary(public_id, resource_type):
    """Delete a file from Cloudinary by public_id"""
    cloudinary_type = CLOUDINARY_RESOURCE_TYPE_MAP.get(resource_type, 'raw')
    cloudinary.uploader.destroy(public_id, resource_type=cloudinary_type)