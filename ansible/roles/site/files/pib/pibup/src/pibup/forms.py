from django import forms

class UploadFileForm(forms.Form):
    file = forms.FileField()
    load = forms.BooleanField(required=False, initial=True,
            label="Load onto the FPGA after upload (.bit files)")
