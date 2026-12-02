"use strict";
const {test}=require("node:test");
const assert=require("node:assert/strict");
const offer=require("../web/commercial-plan.js");

test("CFiscal comercial: R$100 compra avulsa 7 dias para multiplas empresas",()=>{
  assert.equal(offer.code,"CFISCAL-7D");
  assert.equal(offer.priceCents,10000);
  assert.equal(offer.currency,"BRL");
  assert.equal(offer.durationHours,168);
  assert.equal(offer.billing,"ONE_TIME");
  assert.equal(offer.renewal,"MANUAL");
  assert.equal(offer.licensedUsers,1);
  assert.equal(offer.scope,"MULTIPLAS_EMPRESAS_CONSULTA");
  assert.equal(offer.status,"PRE_LANCAMENTO");
});
