with
    table_pat as (
        select *
        from edbm_zpat.ehop_patient_mapping
        where 
            retrait = '0'
            and ipp in (
                select *
                from etude_fract_sema_ref
            )
            and ipp not in (
                select ipp
                from noyau_eds.patients_opposition
            )
    ),
    table_sej as (
        select es.*, esm.iep
        from edbm_eds.ehop_sejour es
        left join edbm_zpat.ehop_sejour_mapping esm
            on es.id_sej = esm.id_sej
    ),
    table_doc as (
        select *
        from edbm_eds.ehop_entrepot
        where
            type_doc not in (
                'RSS', 
                'RUM', 
                'LN:11502-2', 
                'HISTORIQUE', 
                'ORDSORT'
            )
            and titre not in (
                'Rapport d''intervention', 
                'check list HAS de l''intervention'
            )
    ),
    table_finale as (
        select 
            eh.id_entrepot id_doc, 
            eh.id_sej, 
            eh.id_pat, 
            es.iep id_iep, 
            epm.ipp id_ipp, 
            ep.sexe pat_sexe,
            coalesce(trunc((es.date_entree - ep.datenais) / 365.25, 2), age_pat) pat_age,
            ep.datenais pat_date_nais, 
            epz.cp pat_cp,
            es.date_entree sej_date_entree, 
            es.date_sortie sej_date_sortie, 
            eh.datesignature doc_date_signature, 
            eh.uf doc_uf_code, 
            str.libelle_uf doc_uf_libelle, 
            eh.type_doc doc_type, 
            eh.titre doc_titre, 
            regexp_replace(eh.texte_affichage, '(&#160;)+', ' ') doc_texte
        from table_doc eh
        inner join table_pat epm 
            on eh.id_pat = epm.id_pat
        left join table_sej es 
            on eh.id_sej = es.id_sej
        left join edbm_eds.ehop_patient ep
                on eh.id_pat = ep.id_pat
        left join edbm_zpat.ehop_patient epz
            on eh.id_pat = epz.id_pat
        left join sas_eds.structure_chu_historique_2025 str
                on extract(year from date_entree) = str.exercice
               and eh.uf = str.code_uf
    )
select *
from table_finale