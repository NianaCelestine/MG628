"""Small-data ML models. No external services, synthetic observations or ticket forecasts."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge
from sklearn.decomposition import PCA

ANNUAL_TARGETS=['stay_over_arrivals','cruise_passenger_arrivals']

def _regression(cat, num):
    return make_pipeline(ColumnTransformer([('category',OneHotEncoder(handle_unknown='ignore'),cat),('number',StandardScaler(),num)]),Ridge(alpha=2.0))

def _fit_predict(train, future, cat, num):
    model=_regression(cat,num)
    model.fit(train,np.log1p(train.actual))
    return np.maximum(0,np.expm1(model.predict(future)))

def accuracy(frame):
    if frame.empty or frame.actual.abs().sum()==0: raise ValueError('No valid evaluation observations.')
    return {name: {'MAE':float((frame.actual-frame[col]).abs().mean()),'WAPE':float((frame.actual-frame[col]).abs().sum()/frame.actual.abs().sum()*100)} for name,col in [('Ridge','prediction'),('Naive','baseline')]}

def annual_model(d,target,asof=2025):
    """One-year-ahead pooled log Ridge. Each fold fits strictly earlier years."""
    if target not in ANNUAL_TARGETS: raise ValueError('Unknown visitor segment.')
    a=d.loc[d.year.le(asof),['country_iso3','market','year',target]].rename(columns={target:'actual'}).sort_values(['country_iso3','year'])
    if a.duplicated(['country_iso3','year']).any(): raise ValueError('Duplicate annual records.')
    lag=a[['country_iso3','year','actual']].rename(columns={'actual':'baseline'}).assign(year=lambda x:x.year+1)
    a=a.merge(lag,on=['country_iso3','year'],how='left');a['lag_log']=np.log1p(a.baseline)
    usable=a.dropna(subset=['actual','baseline']).copy()
    cat=['country_iso3'];num=['lag_log','year'];folds=[]
    for y in range(2022,asof+1):
        train=usable[usable.year.lt(y)];test=usable[usable.year.eq(y)].copy()
        if len(train)<18 or test.empty: continue
        test['prediction']=_fit_predict(train,test,cat,num);test['training_end']=int(train.year.max());folds.append(test)
    if not folds: raise ValueError('Insufficient annual holdout periods.')
    test=pd.concat(folds,ignore_index=True)
    future=a[a.year.eq(asof)][['country_iso3','market','actual']].rename(columns={'actual':'baseline'}).dropna().assign(year=asof+1)
    future['lag_log']=np.log1p(future.baseline);future['prediction']=_fit_predict(usable,future,cat,num)
    future['training_end']=int(usable.year.max())
    return future,test,accuracy(test)

def monthly_model(raw):
    """Direct 12-month-ahead seasonal Ridge; forecast uses observed same-month prior year only."""
    a=raw[raw.origin_group_as_published.eq('Total visitors')][['month','visitor_arrivals']].copy()
    a['date']=pd.to_datetime(a.month);a=a.rename(columns={'visitor_arrivals':'actual'}).drop(columns='month').sort_values('date')
    if a.date.duplicated().any(): raise ValueError('Duplicate monthly totals.')
    a=a.dropna(subset=['actual']);a['month_num']=a.date.dt.month.astype(str);a['year']=a.date.dt.year
    lag=a[['date','actual']].rename(columns={'actual':'baseline'});lag['date']=lag.date+pd.DateOffset(years=1)
    a=a.merge(lag,on='date',how='left');a['lag_log']=np.log1p(a.baseline);usable=a.dropna(subset=['baseline']).copy()
    cat=['month_num'];num=['lag_log','year'];folds=[]
    for y in [2023,2024,2025]:
        train=usable[usable.date.lt(pd.Timestamp(y,1,1))];test=usable[usable.year.eq(y)].copy()
        if len(test)!=12: continue
        test['prediction']=_fit_predict(train,test,cat,num);test['training_end']=train.date.max();folds.append(test)
    if not folds: raise ValueError('Insufficient complete monthly holdouts.')
    test=pd.concat(folds,ignore_index=True);last=a.date.max()
    future=pd.DataFrame({'date':pd.date_range(last+pd.offsets.MonthBegin(1),periods=12,freq='MS')}).merge(lag,on='date',how='left')
    if future.baseline.isna().any(): raise ValueError('Latest 12 months must be observed for forecast.')
    future['month_num']=future.date.dt.month.astype(str);future['year']=future.date.dt.year;future['lag_log']=np.log1p(future.baseline)
    future['prediction']=_fit_predict(usable,future,cat,num);future['training_end']=usable.date.max()
    return future,test,accuracy(test),a

PROFILE_FEATURES=['Population (log)','GDP per capita (log)','Internet adoption (%)','Stay-over per resident (log1p)','Cruise per resident (log1p)']
def market_profiles(d,asof):
    """Unsupervised PCA on complete historical country-years, not a commercial score."""
    a=d[d.year.le(asof)].copy()
    a[PROFILE_FEATURES[0]]=np.log(a.population);a[PROFILE_FEATURES[1]]=np.log(a.gdp_per_capita_usd);a[PROFILE_FEATURES[2]]=a.internet_users_pct
    a[PROFILE_FEATURES[3]]=np.log1p(a.stay_over_arrivals/a.population);a[PROFILE_FEATURES[4]]=np.log1p(a.cruise_passenger_arrivals/a.population)
    clean=a.dropna(subset=PROFILE_FEATURES).copy()
    counts=clean.groupby('year').country_iso3.nunique();complete=counts[counts.eq(d.country_iso3.nunique())]
    if complete.empty or len(clean)<10: raise ValueError('Insufficient complete country-years.')
    y=int(complete.index.max());z=StandardScaler().fit_transform(clean[PROFILE_FEATURES]);pca=PCA(n_components=2,svd_solver='full');coords=pca.fit_transform(z)
    clean[['PC1','PC2']]=coords;loadings=pd.DataFrame(pca.components_.T,index=PROFILE_FEATURES,columns=['PC1','PC2'])
    return clean[clean.year.eq(y)].copy(),loadings,pca.explained_variance_ratio_,len(clean),y
