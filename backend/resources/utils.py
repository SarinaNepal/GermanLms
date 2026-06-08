import cloudinary.uploader


CLOUDINARY_RESOURCE_TYPE_MAP = {
    'pdf': 'raw',
    'audio': 'video',
    'image': 'image',
}


def upload_to_cloudinary(file, resource_type, title, eager=None):
    """
    Upload a file to Cloudinary and return (file_url, public_id, thumbnail_url)
    """
    cloudinary_type = CLOUDINARY_RESOURCE_TYPE_MAP.get(resource_type, 'raw')

    upload_params = {
        'resource_type': cloudinary_type,
        'folder': f"deutschweg/{resource_type}s",
        'public_id': f"{title.replace(' ', '_').lower()}",
        'overwrite': False,
        'unique_filename': True,
        'access_mode': 'public',
        'type': 'upload',
    }

    if eager:
        upload_params['eager'] = eager

    result = cloudinary.uploader.upload(file, **upload_params)

    file_url = result['secure_url']
    public_id = result['public_id']

    # Get thumbnail from eager result if available
    thumbnail_url = ''
    if eager and result.get('eager'):
        thumbnail_url = result['eager'][0].get('secure_url', '')

    return file_url, public_id, thumbnail_url


def delete_from_cloudinary(public_id, resource_type):
    """Delete a file from Cloudinary by public_id"""
    cloudinary_type = CLOUDINARY_RESOURCE_TYPE_MAP.get(resource_type, 'raw')
    cloudinary.uploader.destroy(public_id, resource_type=cloudinary_type)