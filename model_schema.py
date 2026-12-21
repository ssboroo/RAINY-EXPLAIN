TEXT={'type':'string','minLength':1,'maxLength':180}
CHOICE={'type':'array','items':TEXT,'minItems':4,'maxItems':4}
FIELDS={'line':TEXT,'game':CHOICE,'test':CHOICE,'task':TEXT,'example':TEXT}
CARD={'type':'object','properties':FIELDS,'required':list(FIELDS),'additionalProperties':False}
SCHEMA={'type':'object','properties':{'cards':{'type':'array','items':CARD,'minItems':3,'maxItems':6}},
        'required':['cards'],'additionalProperties':False}
