import test from "node:test";
import assert from "node:assert/strict";
import { filterInstruments } from "../src/features/instruments/search.ts";
const rows = [{id:"DEMO-1",name:"Global equity",market:"XETR",currency:"EUR"},{id:"DEMO-2",name:"US income",market:"XETR",currency:"EUR"}];
test("empty and whitespace searches return all rows",()=>{assert.deepEqual(filterInstruments(rows,""),rows);assert.deepEqual(filterInstruments(rows,"  "),rows)});
test("search is case insensitive and trims whitespace",()=>assert.deepEqual(filterInstruments(rows," GLOBAL "),[rows[0]]));
test("search matches identifier, market and currency",()=>{assert.deepEqual(filterInstruments(rows,"demo-2"),[rows[1]]);assert.deepEqual(filterInstruments(rows,"xetr"),rows);assert.deepEqual(filterInstruments(rows,"eur"),rows)});
test("unmatched query returns no rows",()=>assert.deepEqual(filterInstruments(rows,"missing"),[]));
