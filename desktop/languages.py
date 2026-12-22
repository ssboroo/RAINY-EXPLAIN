"""Fixed voice identifiers. Preserve legacy Mongolian project indices 0–81."""
LANGUAGES={
    'Англи':('en-us','en-US-JennyNeural','en-US-GuyNeural','Welcome to our studio.'),
    'Орос':('ru','ru-RU-SvetlanaNeural','ru-RU-DmitryNeural','Добро пожаловать.'),
    'Герман':('de','de-DE-KatjaNeural','de-DE-ConradNeural','Guten Morgen.'),
    'Франц':('fr-fr','fr-FR-DeniseNeural','fr-FR-HenriNeural','Bonjour tout le monde.'),
    'Испани':('es','es-ES-ElviraNeural','es-ES-AlvaroNeural','Hola, buenos días.'),
    'Итали':('it','it-IT-ElsaNeural','it-IT-DiegoNeural','Buongiorno a tutti.'),
    'Португал':('pt-br','pt-BR-FranciscaNeural','pt-BR-AntonioNeural','Bom dia a todos.'),
    'Турк':('tr','tr-TR-EmelNeural','tr-TR-AhmetNeural','Merhaba dünya.'),
    'Польш':('pl','pl-PL-ZofiaNeural','pl-PL-MarekNeural','Dzień dobry wszystkim.'),
    'Нидерланд':('nl','nl-NL-ColetteNeural','nl-NL-MaartenNeural','Goedemorgen allemaal.'),
    'Украин':('uk','uk-UA-PolinaNeural','uk-UA-OstapNeural','Доброго ранку.'),
}
ONLINE={1:'mn-MN-YesuiNeural',2:'mn-MN-BataaNeural'}
OFFLINE={0:'mn'}
EXTRA=[]
for language,(local,female,male,sample) in LANGUAGES.items():
    index=82+len(EXTRA)
    EXTRA.extend([language+' · Дотоод',language+' · Эмэгтэй · Онлайн',language+' · Эрэгтэй · Онлайн'])
    OFFLINE[index]=local
    ONLINE[index+1]=female
    ONLINE[index+2]=male
