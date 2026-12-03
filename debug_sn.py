from modules.workflow_generator import WorkflowGeneratorEngine
jd = 'ServiceNow Developer. Implement ITSM workflows, automate using Flow Designer, and integrate via IntegrationHub. Requirements: ServiceNow ITSM incident change and request workflows, Flow Designer automation flows, IntegrationHub spoke configuration, Script Includes and Business Rules, Service Catalog items, Update Set packaging.'
engine = WorkflowGeneratorEngine()
cpd = engine.generate_complete_proposal(job_title='ServiceNow Developer ITSM', job_description=jd, client_name='Rachel')
print('assumptions:', cpd.assumptions)
arch = cpd.technical_architecture
print('arch.assumptions:', getattr(arch, 'assumptions', None))
ft = (cpd.cover_letter or '') + chr(10) + (cpd.full_proposal_text or '')
import re
found = 'integrationhub' in ft.lower()
print('IntegrationHub in full text:', found)
for line in ft.split(chr(10)):
    if 'integrationhub' in line.lower():
        print('  LINE:', repr(line[:100]))
