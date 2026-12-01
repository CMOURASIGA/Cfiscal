"use strict";
/* Análise de sensibilidade de preço e margem, NÃO é apuração fiscal oficial. */
(function(root){
  const round=v=>Math.round((v+Number.EPSILON)*100)/100;
  function calculate({revenue,cost,margin,rate}={}){
    const values=[revenue,cost,margin,rate];
    if(values.some(v=>v===null||v===undefined||v===""||!Number.isFinite(Number(v))))return {status:"missing"};
    const [r,c,m,t]=values.map(Number);
    if(r<0||c<0||m<0||m>=.95||t<0||t>=1)return {status:"invalid"};
    const estimatedTax=round(r*t);
    const profit=round(r-c-estimatedTax);
    const actualMargin=r>0?round(profit/r*100):null;
    const denominator=1-m-t;
    return {status:"ok",revenue:r,cost:c,rate:t,desiredMargin:m*100,
      estimatedTax,profit,actualMargin,
      targetPrice:denominator>0?round(c/denominator):null,
      breakEvenPrice:t<1?round(c/(1-t)):null,
      formula:"Preço alvo = custos / (1 - margem desejada - alíquota efetiva hipotética)"};
  }
  root.CFiscalFinanceEngine=Object.freeze({calculate});
  if(typeof module!=="undefined"&&module.exports)module.exports={calculate};
})(typeof window!=="undefined"?window:globalThis);
