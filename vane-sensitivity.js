/* Sensitivity uses paired, unqualified readings from the requested GeoGIS workbook. */
const VANE_SENSITIVITY_WORKBOOK='A070212_Vingeforsøg.xlsx';
function fieldVaneSensitivity(record){
 if(!record.source?.endsWith(VANE_SENSITIVITY_WORKBOOK))return null;
 const peak=record.cfv_kPa,residual=record.crv_kPa,reasons=[];
 for(let [label,key] of [['Peak','qualifier_intact'],['Residual','qualifier_remoulded']]){let qualifier=String(record[key]??'').trim();if(qualifier)reasons.push(label+' vane result is qualified: '+qualifier);}
 if(!Number.isFinite(peak)||peak<=0)reasons.push('Peak vane strength is missing or non-positive');
 if(!Number.isFinite(residual)||residual<=0)reasons.push('Residual vane strength is missing or non-positive');
 const ratio=reasons.length?null:peak/residual;
 if(ratio!==null&&!Number.isFinite(ratio))reasons.push('Sensitivity ratio is not finite');
 return {...record,cfvr_kPa:residual,sensitivity_reported:record.sensitivity??null,sensitivity_calculated:reasons.length?null:ratio,sensitivity_formula:'cfv_kPa / crv_kPa',sensitivity_exclusion:reasons.join('; '),plot_excluded:reasons.length>0,peak_source_cell:'H'+record.source_row,residual_source_cell:'K'+record.source_row,reported_sensitivity_source_cell:'L'+record.source_row};
}
function fieldVaneSensitivitySymbol(location){return location==='TSH.B2-A'?'square':location==='TSH.B3-A'?'triangle':'circle';}
if(typeof module!=='undefined'&&module.exports)module.exports={fieldVaneSensitivity,VANE_SENSITIVITY_WORKBOOK};
