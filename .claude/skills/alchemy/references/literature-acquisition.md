# Scientific literature discovery and acquisition

Use this when research exposes a source gap. The project adapter defines search,
archive, source resolution, authorization, and integration authority; this method
grants no new access or scientific status.

## Search and qualify

1. State the knowledge gap in the current mission and search the configured
   local corpus first. Resolve relevant existing records and note coverage or
   access limits. An empty result means the configured corpus did not retrieve a
   source for that query; it does not show that no source exists.
2. If the local material is insufficient, search authoritative discovery
   services and publishers. Prefer primary research, the publisher's record,
   the canonical DOI, and the author's or recognized repository copy. Search
   snippets, abstracts, and ranking help discover sources; they are not a
   substitute for reading the relevant methods, results, limitations, and
   negative findings.
3. Assess these properties separately for each source:

   | Property | Record |
   | --- | --- |
   | Accessibility | Where the item can currently be read or downloaded, and any access restriction. |
   | Copyright and retention rights | The exact license or permission that allows the planned local copy or redistribution; unknown stays unknown. |
   | Privacy and confidentiality | Whether the material contains personal, confidential, or restricted information. Publicly published work is not confidential only because it is stored in a private archive. |
   | Scientific authority | Source type, publication or review status, authorship, and why this source is suitable for the question. |
   | Relevance | The specific mission premise or discriminator the source may inform. |
   | Assessment | `unassessed` until the relevant content has been read and evaluated in context. |

   Accessibility, a DOI, scholarly authority, and scientific relevance do not
   imply permission to retain a PDF. An open web page does not itself establish
   a redistribution license. When the rights basis is unclear or access is
   restricted, do not bypass the restriction or acquire the document; preserve
   permitted bibliographic metadata and identify what would authorize access.

## Deduplicate and acquire

Before copying bytes, check existing records and archive intake for all three
identities:

- normalized DOI (case-fold and remove DOI URL/prefix wrappers);
- bibliographic identity (normalized title, author list, and publication year);
- content SHA-256.

An identical DOI with a different version or hash is a version/provenance case,
not an instruction to overwrite. An identical hash under different metadata is
a conflict to resolve. Reuse an existing copy when its version, provenance,
rights, and access scope satisfy the mission; record a new discovery reference
without creating duplicate bytes.

Acquire only through a permitted publisher or repository route. Preserve the
retrieved bytes as received. Place permitted documents in the project's
designated private archive incoming area, never in the active code repository.
Keep the intake record beside the archive copy or in its existing metadata
workflow. Record at least the citation, DOI, canonical source URL and version,
retrieval date, acquisition route, license/permission basis, privacy class,
authority and relevance rationale, assessment state, and computed content
hash. Do not copy private source lists, local paths, or passages into public
records. A published-source PDF may require private storage for project
workflow; archive privacy does not convert it into confidential personal data,
and a public license does not require placing it in the active repository.

If the source cannot be acquired legally, keep the discovery and allowed public
metadata separate from an acquisition result. Mark the content unavailable or
unassessed, and continue only with an accessible authorized source or report
the knowledge gap.

## Index, read, and assess

After archive intake, incrementally refresh the project's local index and
confirm the new source's hash, exact reference, location, and access class.
Indexing means only that the configured extractor produced searchable material.
Read the relevant passage in its full argument and method context under the
source's privacy and inference policy. Assess equations, assumptions, controls,
uncertainties, limitations, and negative results; inspect figures directly when
they carry material evidence. Keep search, acquisition, indexing, reading,
interpretation, independent review, and scientific acceptance as distinct
states. Retrieval rank, local availability, or a passing provenance check does
not promote a claim. Only the project's ordinary review and human-authority
path may integrate a justified result into its canonical scientific owner.
