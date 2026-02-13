from django.db import models

# Create your models here.
types=(
  ("it", "Information Technology"),  # db_value="it", display="Information Technology"
    ("finance", "Finance"),
    ("healthcare", "Healthcare"),
    ("education", "Education"),
)

class Company(models.Model):
  company_name=models.CharField(max_length=50,null=False,blank=False)
  company_id=models.AutoField(primary_key=True)
  location=models.CharField(max_length=50,null=False,blank=False)
  about=models.CharField(max_length=50,null=False,blank=False)
  type=models.CharField(max_length=50,choices=(types))
  