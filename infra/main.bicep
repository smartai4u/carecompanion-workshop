// CareCompanion workshop infrastructure. Deploy at resource group scope.
targetScope = 'resourceGroup'

@description('Azure region. Must offer the chat model, Content Understanding and agents.')
param location string = resourceGroup().location

@description('Object ID of the user who will run the labs.')
param principalId string

@allowed([ 'User', 'ServicePrincipal' ])
param principalType string = 'User'

param chatModelName string = 'gpt-5.4-mini'
param chatModelVersion string = '2026-03-17'
@description('Capacity in thousands of tokens per minute.')
param chatCapacity int = 100

param embeddingModelName string = 'text-embedding-3-large'
param embeddingModelVersion string = '1'
param embeddingCapacity int = 50

@description('Deploy Azure AI Search for the optional lab. Billed hourly unless the SKU is free.')
param deploySearch bool = false

@allowed([ 'free', 'basic' ])
param searchSku string = 'basic'

var suffix = take(uniqueString(resourceGroup().id), 8)
var accountName = 'cc-foundry-${suffix}'
var projectName = 'carecompanion'
var tags = { workload: 'carecompanion-workshop' }

// Built-in role definition IDs
var roles = {
  foundryUser: '53ca6127-db72-4b80-b1b0-d745d6d5456d'
  cognitiveServicesUser: 'a97b65f3-24c7-4388-baec-2e87135dc908'
  searchServiceContributor: '7ca78c08-252a-4471-8644-bb5ff32d4ba0'
  searchIndexDataContributor: '8ebe5a00-799e-43f5-93ac-243d3dce84a7'
}

resource account 'Microsoft.CognitiveServices/accounts@2025-06-01' = {
  name: accountName
  location: location
  tags: tags
  kind: 'AIServices'
  sku: { name: 'S0' }
  identity: { type: 'SystemAssigned' }
  properties: {
    allowProjectManagement: true
    customSubDomainName: accountName
    disableLocalAuth: true
    publicNetworkAccess: 'Enabled'
  }
}

resource project 'Microsoft.CognitiveServices/accounts/projects@2025-06-01' = {
  parent: account
  name: projectName
  location: location
  tags: tags
  identity: { type: 'SystemAssigned' }
  properties: {
    displayName: 'CareCompanion'
    description: 'Healthcare assistant workshop (synthetic data only)'
  }
}

// Guardrail: stricter than the default, and blocks jailbreaks and indirect prompt injection.
var harmCategories = [ 'Hate', 'Sexual', 'Violence', 'Selfharm' ]
var harmFilters = flatten(map(harmCategories, category => [
  { name: category, source: 'Prompt', enabled: true, blocking: true, severityThreshold: 'Medium' }
  { name: category, source: 'Completion', enabled: true, blocking: true, severityThreshold: 'Medium' }
]))

resource guardrail 'Microsoft.CognitiveServices/accounts/raiPolicies@2025-06-01' = {
  parent: account
  name: 'carecompanion-guardrail'
  // The Foundry resource accepts one change at a time, so child resources are chained.
  dependsOn: [ project ]
  properties: {
    basePolicyName: 'Microsoft.DefaultV2'
    mode: 'Default'
    contentFilters: concat(harmFilters, [
      { name: 'Jailbreak', source: 'Prompt', enabled: true, blocking: true }
      { name: 'Indirect Attack', source: 'Prompt', enabled: true, blocking: true }
    ])
  }
}

resource chat 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: account
  name: chatModelName
  sku: { name: 'GlobalStandard', capacity: chatCapacity }
  properties: {
    model: { format: 'OpenAI', name: chatModelName, version: chatModelVersion }
    raiPolicyName: guardrail.name
  }
}

resource embedding 'Microsoft.CognitiveServices/accounts/deployments@2025-06-01' = {
  parent: account
  name: embeddingModelName
  sku: { name: 'GlobalStandard', capacity: embeddingCapacity }
  properties: {
    model: { format: 'OpenAI', name: embeddingModelName, version: embeddingModelVersion }
  }
  // Deployments on one account must be created one at a time.
  dependsOn: [ chat ]
}

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'cc-logs-${suffix}'
  location: location
  tags: tags
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: 30
  }
}

resource insights 'Microsoft.Insights/components@2020-02-02' = {
  name: 'cc-insights-${suffix}'
  location: location
  tags: tags
  kind: 'web'
  properties: {
    Application_Type: 'web'
    WorkspaceResourceId: logs.id
  }
}

resource insightsConnection 'Microsoft.CognitiveServices/accounts/projects/connections@2025-06-01' = {
  parent: project
  name: 'appinsights'
  dependsOn: [ embedding ]
  properties: {
    category: 'AppInsights'
    target: insights.id
    authType: 'ApiKey'
    isSharedToAll: true
    credentials: { key: insights.properties.ConnectionString }
    metadata: { ApiType: 'Azure', ResourceId: insights.id }
  }
}

resource search 'Microsoft.Search/searchServices@2025-05-01' = if (deploySearch) {
  name: 'cc-search-${suffix}'
  location: location
  tags: tags
  sku: { name: searchSku }
  identity: { type: 'SystemAssigned' }
  properties: {
    replicaCount: 1
    partitionCount: 1
    semanticSearch: 'free'
    disableLocalAuth: true
  }
}

resource userAccountRoles 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for role in [ roles.foundryUser, roles.cognitiveServicesUser ]: {
  scope: account
  name: guid(account.id, principalId, role)
  properties: {
    principalId: principalId
    principalType: principalType
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', role)
  }
}]

resource userSearchRoles 'Microsoft.Authorization/roleAssignments@2022-04-01' = [for role in [ roles.searchServiceContributor, roles.searchIndexDataContributor ]: if (deploySearch) {
  scope: search
  name: guid(resourceGroup().id, 'search', principalId, role)
  properties: {
    principalId: principalId
    principalType: principalType
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', role)
  }
}]

output projectEndpoint string = 'https://${accountName}.services.ai.azure.com/api/projects/${projectName}'
output resourceEndpoint string = 'https://${accountName}.services.ai.azure.com/'
output chatDeployment string = chat.name
output embeddingDeployment string = embedding.name
output searchEndpoint string = deploySearch ? 'https://cc-search-${suffix}.search.windows.net' : ''
output appInsightsConnectionString string = insights.properties.ConnectionString
