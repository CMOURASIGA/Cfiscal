"use strict";
(function(root){
  const plan=Object.freeze({
    code:"CFISCAL-7D",title:"CFiscal | Acesso de 7 dias",
    priceCents:10000,currency:"BRL",durationHours:168,
    billing:"ONE_TIME",renewal:"MANUAL",
    scope:"MULTIPLAS_EMPRESAS_CONSULTA",licensedUsers:1,
    storage:"BROWSER_LOCALSTORAGE",status:"PRE_LANCAMENTO",
    version:"2026-12-02-1"
  });
  root.CFiscalCommercialPlan=plan;
  if(typeof module!=="undefined"&&module.exports)module.exports=plan;
})(typeof window!=="undefined"?window:globalThis);
