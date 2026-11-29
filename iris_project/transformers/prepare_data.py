

import pandas as pd
from sklearn.model_selection import train_test_split

if 'transformer' not in globals():
    try:
        from mage_ai.data_preparation.decorators import transformer
    except ModuleNotFoundError as error:
        if error.name != 'mage_ai':
            raise

        def transformer(func):
            return func

if 'test' not in globals():
    try:
        from mage_ai.data_preparation.decorators import test
    except ModuleNotFoundError as error:
        if error.name != 'mage_ai':
            raise

        def test(func):
            return func


@transformer
def transform(df, *args, **kwargs):

    train_df, test_df = train_test_split(
        df,
        test_size=0.2,
        random_state=42
    )

    train_df = train_df.copy()
    test_df = test_df.copy()

    train_df['split'] = 'train'
    test_df['split'] = 'test'

    result = pd.concat([train_df, test_df])

    print('Train rows:', len(train_df), '| Test rows:', len(test_df))

    return result


@test
def test_output(output, *args):
    assert 'split' in output.columns
    assert (output['split'] == 'train').sum() == 120
    assert (output['split'] == 'test').sum() == 30
