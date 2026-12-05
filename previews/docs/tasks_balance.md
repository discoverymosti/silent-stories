> ## Documentation Index
> Fetch the complete documentation index at: https://docs.aireiter.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Query Balance

> - Query user points balance
- Get remaining free quota counts for each model


## Authorizations

**Authorization** `string` *required*

All endpoints require authentication using a Bearer Token.

Get the API Key:

Visit the [API Key management page](https://aireiter.com/keys) to obtain your API Key.

Include in the request headers:

```
Authorization: Bearer YOUR_API_KEY
```

## Response

**statusCode** `number`

HTTP status code, 200 means success

**message** `string`

Prompt message, empty string if successful

**data** `object`

Return data

**Properties**

**credits** `number`

User's current credit balance

**free\_quotas** `array`

Free quota information for each model

**Array Element Properties**

**model\_key** `string`

Model identifier

**total** `number`

Total free quota count

**used** `number`

Number of times used

**remaining** `number`

Remaining available count

**ok** `boolean`

Whether the request was successful

```bash cURL theme={null}
curl --request GET \
  --url 'https://aireiter.com/api/openapi/balance' \
  --header 'Authorization: Bearer <token>'
```

```python Python theme={null}
import requests

url = "https://aireiter.com/api/openapi/balance"

headers = {
    "Authorization": "Bearer <token>"
}

response = requests.get(url, headers=headers)

print(response.json())
```

```javascript JavaScript theme={null}
const url = "https://aireiter.com/api/openapi/balance";

const headers = {
  "Authorization": "Bearer <token>"
};

fetch(url, {
  method: "GET",
  headers: headers
})
  .then(response => response.json())
  .then(data => console.log(data))
  .catch(error => console.error('Error:', error));
```

```go Go theme={null}
package main

import (
    "fmt"
    "io/ioutil"
    "net/http"
)

func main() {
    url := "https://aireiter.com/api/openapi/balance"

    req, _ := http.NewRequest("GET", url, nil)
    req.Header.Set("Authorization", "Bearer <token>")

    client := &http.Client{}
    resp, err := client.Do(req)
    if err != nil {
        panic(err)
    }
    defer resp.Body.Close()

    body, _ := ioutil.ReadAll(resp.Body)
    fmt.Println(string(body))
}
```

```java Java theme={null}
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;

public class Main {
    public static void main(String[] args) {
        try {
            URL url = new URL("https://aireiter.com/api/openapi/balance");
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setRequestProperty("Authorization", "Bearer <token>");

            BufferedReader br = new BufferedReader(new InputStreamReader(conn.getInputStream()));
            String line;
            StringBuilder response = new StringBuilder();
            while ((line = br.readLine()) != null) {
                response.append(line);
            }
            br.close();

            System.out.println(response.toString());
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
```

```php PHP theme={null}
<?php

$url = "https://aireiter.com/api/openapi/balance";

$ch = curl_init($url);
curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
curl_setopt($ch, CURLOPT_HTTPHEADER, array(
    "Authorization: Bearer <token>"
));

$response = curl_exec($ch);
curl_close($ch);

echo $response;
?>
```

```ruby Ruby theme={null}
require 'net/http'
require 'json'
require 'uri'

url = URI.parse("https://aireiter.com/api/openapi/balance")

http = Net::HTTP.new(url.host, url.port)
request = Net::HTTP::Get.new(url.path)
request["Authorization"] = "Bearer <token>"

response = http.request(request)
puts response.body
```

```swift Swift theme={null}
import Foundation

let url = URL(string: "https://aireiter.com/api/openapi/balance")!
var request = URLRequest(url: url)
request.httpMethod = "GET"
request.setValue("Bearer <token>", forHTTPHeaderField: "Authorization")

let task = URLSession.shared.dataTask(with: request) { data, response, error in
    if let error = error {
        print("Error: \(error)")
        return
    }

    if let data = data, let responseString = String(data: data, encoding: .utf8) {
        print(responseString)
    }
}

task.resume()
```

```csharp C# theme={null}
using System;
using System.Net.Http;
using System.Threading.Tasks;

class Program
{
    static async Task Main(string[] args)
    {
        var url = "https://aireiter.com/api/openapi/balance";

        using var client = new HttpClient();
        client.DefaultRequestHeaders.Add("Authorization", "Bearer <token>");
        var response = await client.GetAsync(url);
        var result = await response.Content.ReadAsStringAsync();

        Console.WriteLine(result);
    }
}
```

```dart Dart theme={null}
import 'dart:convert';
import 'package:http/http.dart' as http;

void main() async {
  final url = Uri.parse('https://aireiter.com/api/openapi/balance');

  final response = await http.get(
    url,
    headers: {
      'Authorization': 'Bearer <token>',
    },
  );

  print(response.body);
}
```

```json 200 theme={null}
{
  "statusCode": 200,
  "message": "",
  "data": {
    "credits": 500,
    "free_quotas": [
      {
        "model_key": "nano_banana_v2",
        "total": 10,
        "used": 3,
        "remaining": 7
      }
    ]
  },
  "ok": true
}
```

```json 401 theme={null}
{
  "statusCode": 401,
  "message": "Unauthorized",
  "ok": false
}
```

```json 500 theme={null}
{
  "error": {
    "code": 500,
    "message": "Internal server error, please try again later"
  }
}
```


This documentation is built and hosted on [Mintlify](https://mintlify.com), a developer documentation platform.