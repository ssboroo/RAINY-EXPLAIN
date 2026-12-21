"""Run with a local Ollama model; use synthetic public input only."""
from lessons import generate

if __name__=='__main__':
    import os
    os.environ['MODEL_TEST']='1'
    cards=generate('Усны эргэлт',4,topic=True)
    assert 3<=len(cards)<=6
    assert all(any('А'<=ch<='я' or ch in 'ӨөҮү' for ch in card['line']) for card in cards)
    print('Generated',len(cards),'validated lesson cards')
